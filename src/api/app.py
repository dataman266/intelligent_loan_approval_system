"""FastAPI Backend for Bank Loan Agent"""
import logging
from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from src.core.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    ApplicationDetail,
    ValidationResult,
    AssessmentResult,
    PaginatedResponse,
    DeleteResponse,
    ErrorResponse,
    ApplicationMetrics,
    IncomeStability,
    EmploymentRisk,
)
from src.utils.loan_utils import (
    validate_loan_data,
    check_application_completeness,
    calculate_income_stability_score,
    calculate_employment_risk,
    get_credit_history_summary,
    get_loan_status,
    calculate_weighted_approval_score,
)
from src.adapters.mcp_client import mcp_client, MCPClientError
from src.agents.langgraph_orchestrator import execute_complete_loan_workflow_langgraph

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Bank Loan Agent API",
    description="REST API for loan application processing and management",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Helper functions
def prepare_application_metrics(loan_data: dict) -> ApplicationMetrics:
    """Prepare application metrics"""
    income_stability_score, stability_desc = calculate_income_stability_score(loan_data)
    risk_level, risk_score = calculate_employment_risk(
        loan_data.get("employment_type", ""),
        loan_data.get("age", 30),
        loan_data.get("income", 0)
    )
    credit_summary = get_credit_history_summary(loan_data.get("credit_score", 600))
    completeness = check_application_completeness(loan_data)
    weighted_score = calculate_weighted_approval_score(loan_data)

    return ApplicationMetrics(
        income_stability=IncomeStability(
            score=income_stability_score,
            description=stability_desc
        ),
        employment_risk=EmploymentRisk(
            level=risk_level,
            score=risk_score
        ),
        credit_summary=credit_summary,
        completeness_percentage=completeness["completeness_percentage"],
        weighted_approval_score=weighted_score
    )


@app.get("/", tags=["Health"])
def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Bank Loan Agent API",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post(
    "/api/applications",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Applications"]
)
async def create_application(app_data: ApplicationCreate):
    """
    Create a new loan application

    - **applicant_id**: Unique applicant identifier
    - **age**: Applicant age (18-100)
    - **income**: Annual income (must be > 0)
    - **employment_type**: Type of employment
    - **credit_score**: Credit score (300-850)
    - **loan_amount**: Requested loan amount (must be > 0)
    - **tenure_months**: Loan tenure in months (6-360)
    - **existing_liabilities**: Existing liabilities (>= 0)
    - **location**: Location (city/state)

    Returns: Created application with assessment metrics
    """
    try:
        logger.info(f"Creating application for applicant: {app_data.applicant_id}")

        # Convert to dict for processing
        loan_data = app_data.model_dump()

        # Ensure application_id exists for orchestration
        if "application_id" not in loan_data or not loan_data.get("application_id"):
            loan_data["application_id"] = app_data.applicant_id

        # Validate data
        validation = validate_loan_data(loan_data)
        if not validation["is_valid"]:
            logger.warning(f"Validation failed for {app_data.applicant_id}: {validation['errors']}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "errors": validation["errors"],
                    "message": "Application validation failed"
                }
            )

        # Check completeness
        completeness = check_application_completeness(loan_data)
        if not completeness["is_complete"]:
            logger.warning(f"Incomplete application for {app_data.applicant_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "missing_fields": completeness["missing_fields"],
                    "invalid_fields": completeness["invalid_fields"],
                    "completeness_percentage": completeness["completeness_percentage"],
                    "message": "Application is incomplete"
                }
            )

        # PHASE 1-3: Execute multi-agent orchestration workflow via LangGraph
        # Invokes Risk Analysis → Decision → Compliance agents via StateGraph
        logger.info(f"Invoking LangGraph orchestration engine for {app_data.applicant_id}")

        orchestrated_result = execute_complete_loan_workflow_langgraph(
            loan_data,
            user_id=app_data.applicant_id
        )

        if not orchestrated_result.get("success"):
            logger.error(f"Orchestration workflow failed: {orchestrated_result.get('error')}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": orchestrated_result.get("error", "Orchestration failed")}
            )

        # Extract results from orchestration
        loan_status = orchestrated_result.get("status", "pending")
        key_metrics = orchestrated_result.get("key_metrics", {})

        loan_data["status"] = loan_status
        loan_data["approval_score"] = key_metrics.get("approval_score")
        loan_data["confidence_level"] = key_metrics.get("confidence_level")
        loan_data["risk_score"] = key_metrics.get("risk_score")

        # Call MCP to save application with full orchestration results
        try:
            mcp_result = mcp_client.create_application(
                applicant_id=app_data.applicant_id,
                age=app_data.age,
                income=app_data.income,
                employment_type=app_data.employment_type,
                credit_score=app_data.credit_score,
                loan_amount=app_data.loan_amount,
                tenure_months=app_data.tenure_months,
                existing_liabilities=app_data.existing_liabilities,
                location=app_data.location,
                status=loan_status,
                approval_probability=key_metrics.get("approval_score"),
                approval_reason=orchestrated_result.get("summary")
            )

            if not mcp_result.get("success"):
                logger.error(f"MCP error creating application: {mcp_result}")
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={"error": "Applicant already has an active application"}
                )

        except MCPClientError as e:
            logger.error(f"MCP client error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": "Database operation failed"}
            )

        # Prepare response with metrics
        metrics = prepare_application_metrics(loan_data)

        response = ApplicationResponse(
            application_id=app_data.applicant_id,
            application_number=mcp_result.get("application_number", f"APP-{app_data.applicant_id}"),
            applicant_id=app_data.applicant_id,
            age=app_data.age,
            income=app_data.income,
            employment_type=app_data.employment_type,
            credit_score=app_data.credit_score,
            loan_amount=app_data.loan_amount,
            tenure_months=app_data.tenure_months,
            existing_liabilities=app_data.existing_liabilities,
            location=app_data.location,
            status=loan_status,
            approval_probability=key_metrics.get("approval_score"),
            approval_reason=orchestrated_result.get("summary"),
            application_timestamp=datetime.utcnow().isoformat(),
            metrics=metrics
        )

        logger.info(f"Successfully created application: {app_data.applicant_id} - Status: {loan_status}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )


@app.get(
    "/api/applications/{application_id}",
    response_model=ApplicationDetail,
    tags=["Applications"]
)
async def get_application(application_id: str):
    """Retrieve a specific loan application by ID"""
    try:
        logger.info(f"Retrieving application: {application_id}")

        mcp_result = mcp_client.get_application(application_id=application_id)

        if not mcp_result.get("success"):
            logger.warning(f"Application not found: {application_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Application not found"}
            )

        application = mcp_result.get("data", {})
        return ApplicationDetail(**application)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )


@app.get(
    "/api/applications/{application_id}/orchestration",
    tags=["Applications"]
)
async def get_application_orchestration_details(application_id: str):
    """
    Retrieve complete orchestration results for an application

    Returns:
    - Risk Analysis Agent results
    - Decision Agent results
    - Compliance Agent results
    - Final status and summary
    - Key metrics (approval score, confidence, risk score)
    """
    try:
        logger.info(f"Retrieving orchestration details for application: {application_id}")

        mcp_result = mcp_client.get_application(application_id=application_id)

        if not mcp_result.get("success"):
            logger.warning(f"Application not found: {application_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Application not found"}
            )

        application = mcp_result.get("data", {})

        # Return orchestration details if available
        return {
            "success": True,
            "application_id": application_id,
            "status": application.get("status"),
            "approval_probability": application.get("approval_probability"),
            "approval_reason": application.get("approval_reason"),
            "metrics": {
                "approval_score": application.get("approval_probability"),
                "reason": application.get("approval_reason")
            },
            "retrieved_timestamp": datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving orchestration details: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )


@app.get(
    "/api/applications",
    response_model=PaginatedResponse,
    tags=["Applications"]
)
async def list_applications(
    app_status: Optional[str] = Query(None, description="Filter by status"),
    employment_type: Optional[str] = Query(None, description="Filter by employment type"),
    location: Optional[str] = Query(None, description="Filter by location"),
    credit_score_min: Optional[int] = Query(None, description="Minimum credit score"),
    credit_score_max: Optional[int] = Query(None, description="Maximum credit score"),
    limit: int = Query(50, ge=1, le=1000, description="Number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """
    List loan applications with optional filters

    Query parameters:
    - **app_status**: Filter by status (pending/approved/rejected)
    - **employment_type**: Filter by employment type
    - **location**: Filter by location
    - **credit_score_min**: Minimum credit score
    - **credit_score_max**: Maximum credit score
    - **limit**: Number of results (default 50, max 1000)
    - **offset**: Pagination offset (default 0)
    """
    try:
        logger.info(f"Listing applications with filters - limit: {limit}, offset: {offset}")

        mcp_result = mcp_client.list_applications(
            app_status=app_status,
            employment_type=employment_type,
            location=location,
            credit_score_min=credit_score_min,
            credit_score_max=credit_score_max,
            limit=limit,
            offset=offset
        )

        # Convert datetime objects to ISO strings
        data = []
        for item in mcp_result.get("data", []):
            if isinstance(item, dict):
                for key, value in item.items():
                    if hasattr(value, 'isoformat'):
                        item[key] = value.isoformat()
            data.append(item)

        return PaginatedResponse(
            success=mcp_result.get("success", True),
            data=data,
            total_count=mcp_result.get("total_count", 0),
            returned_count=mcp_result.get("returned_count", 0),
            limit=limit,
            offset=offset
        )

    except Exception as e:
        logger.error(f"Error listing applications: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )


@app.put(
    "/api/applications/{application_id}",
    response_model=ApplicationDetail,
    tags=["Applications"]
)
async def update_application(application_id: str, update_data: ApplicationUpdate):
    """Update an existing loan application (status/decision only)"""
    try:
        logger.info(f"Updating application: {application_id}")

        mcp_result = mcp_client.update_application(
            application_id=application_id,
            status=update_data.status,
            approval_probability=update_data.approval_probability,
            approval_reason=update_data.approval_reason
        )

        if not mcp_result.get("success"):
            logger.warning(f"Application not found for update: {application_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Application not found"}
            )

        application = mcp_result.get("data", {})

        # Convert datetime objects to ISO strings
        if isinstance(application, dict):
            for key, value in application.items():
                if hasattr(value, 'isoformat'):
                    application[key] = value.isoformat()

        logger.info(f"Successfully updated application: {application_id}")
        return ApplicationDetail(**application)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )


@app.delete(
    "/api/applications/{application_id}",
    response_model=DeleteResponse,
    tags=["Applications"]
)
async def delete_application(application_id: str):
    """Soft delete a loan application"""
    try:
        logger.info(f"Deleting application: {application_id}")

        mcp_result = mcp_client.delete_application(application_id)

        if not mcp_result.get("success"):
            logger.warning(f"Application not found for deletion: {application_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "Application not found"}
            )

        logger.info(f"Successfully deleted application: {application_id}")
        return DeleteResponse(
            success=True,
            message="Application deleted successfully",
            application_id=application_id
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )


@app.post(
    "/api/applications/validate",
    response_model=ValidationResult,
    tags=["Validation"]
)
async def validate_application(app_data: ApplicationCreate):
    """Validate application data without saving"""
    try:
        logger.info(f"Validating application data for: {app_data.applicant_id}")

        loan_data = app_data.model_dump()

        validation = validate_loan_data(loan_data)
        completeness = check_application_completeness(loan_data)

        result = ValidationResult(
            is_valid=validation["is_valid"] and completeness["is_complete"],
            errors=validation["errors"],
            warnings=validation["warnings"],
            completeness_percentage=completeness["completeness_percentage"],
            missing_fields=completeness["missing_fields"],
            invalid_fields=completeness["invalid_fields"]
        )

        return result

    except Exception as e:
        logger.error(f"Error validating application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )


@app.post(
    "/api/applications/assess",
    response_model=AssessmentResult,
    tags=["Assessment"]
)
async def assess_application(app_data: ApplicationCreate):
    """Get detailed assessment of loan application without saving"""
    try:
        logger.info(f"Assessing application for: {app_data.applicant_id}")

        loan_data = app_data.model_dump()

        # Validate first
        validation = validate_loan_data(loan_data)
        if not validation["is_valid"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"errors": validation["errors"]}
            )

        # Get all metrics
        income_stability_score, stability_desc = calculate_income_stability_score(loan_data)
        risk_level, risk_score = calculate_employment_risk(
            loan_data.get("employment_type", ""),
            loan_data.get("age", 30),
            loan_data.get("income", 0)
        )
        credit_summary = get_credit_history_summary(loan_data.get("credit_score", 600))
        completeness = check_application_completeness(loan_data)
        weighted_score = calculate_weighted_approval_score(loan_data)
        decision = get_loan_status(loan_data)

        income = loan_data.get("income", 1)
        existing_liabilities = loan_data.get("existing_liabilities", 0)
        debt_to_income = (existing_liabilities / max(income, 1)) * 100

        assessment = AssessmentResult(
            income_stability_score=income_stability_score,
            income_stability_description=stability_desc,
            employment_risk_level=risk_level,
            employment_risk_score=risk_score,
            credit_summary=credit_summary,
            application_completeness=completeness,
            weighted_approval_score=weighted_score,
            decision=decision,
            debt_to_income_ratio=debt_to_income
        )

        logger.info(f"Assessment complete for {app_data.applicant_id} - Decision: {decision}")
        return assessment

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error assessing application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error"}
    )


if __name__ == "__main__":
    uvicorn.run(
        "bank_loan_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
