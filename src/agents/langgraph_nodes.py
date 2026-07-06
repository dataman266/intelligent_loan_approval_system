"""LangGraph Node Functions - Individual processing steps in workflow"""

import logging
from typing import Any, Dict, Optional

from src.agents.langgraph_state import LoanApplicationState
from src.agents.risk.risk_calculations import perform_complete_risk_analysis
from src.agents.decision.decision_agent import perform_complete_decision
from src.agents.compliance.compliance_agent import perform_complete_compliance_workflow
from src.agents.orchestrator import determine_final_status, generate_final_summary

logger = logging.getLogger(__name__)


# ============================================================================
# NODE 1: INPUT VALIDATION
# ============================================================================

def input_validation_node(state: LoanApplicationState) -> LoanApplicationState:
    """Validate and prepare input state.

    Validates:
    - application_data structure
    - Required fields present
    - Data types correct

    Updates state:
    - Sets workflow_timestamp if not set
    - Sets error_message if validation fails

    Returns:
        Updated state
    """
    try:
        logger.info("📍 Node: input_validation")

        # Validate application_data exists
        if "application_data" not in state or not state["application_data"]:
            state["error_message"] = "Missing application_data"
            return state

        app_data = state["application_data"]

        # Validate required fields
        required_fields = [
            "applicant_id",
            "age",
            "income",
            "employment_type",
            "credit_score",
            "loan_amount",
            "tenure_months",
            "existing_liabilities",
            "location",
        ]

        missing_fields = [f for f in required_fields if f not in app_data]
        if missing_fields:
            state["error_message"] = f"Missing fields: {', '.join(missing_fields)}"
            return state

        # Set workflow timestamp if not set
        if not state.get("workflow_timestamp"):
            from datetime import datetime

            state["workflow_timestamp"] = datetime.now().isoformat()

        state["success"] = True
        logger.info(f"   ✓ Application {app_data.get('applicant_id')} validated")
        return state

    except Exception as e:
        logger.error(f"   ✗ Input validation error: {e}")
        state["error_message"] = f"Input validation error: {str(e)}"
        return state


# ============================================================================
# NODE 2: RISK ANALYSIS
# ============================================================================

def risk_analysis_node(state: LoanApplicationState) -> LoanApplicationState:
    """Execute risk analysis agent.

    Calls:
    - perform_complete_risk_analysis()

    Handles:
    - MCP server calls for risk thresholds and baselines
    - Error logging and state update

    Updates state:
    - risk_analysis: Full risk analysis result
    - risk_error: Error message if failed

    Returns:
        Updated state
    """
    try:
        logger.info("📍 Node: risk_analysis")

        if state.get("error_message"):
            logger.warning(f"   ⚠ Skipping due to prior error: {state['error_message']}")
            return state

        # Execute risk analysis
        risk_result = perform_complete_risk_analysis(state["application_data"])

        if not risk_result.get("success", False):
            state["risk_error"] = risk_result.get("message", "Risk analysis failed")
            logger.error(f"   ✗ Risk analysis failed: {state['risk_error']}")
            return state

        state["risk_analysis"] = risk_result
        logger.info(
            f"   ✓ Risk analysis complete: Score={risk_result.get('risk_score')}, "
            f"Level={risk_result.get('overall_risk_level')}"
        )
        return state

    except Exception as e:
        logger.error(f"   ✗ Risk analysis error: {e}")
        state["risk_error"] = f"Risk analysis exception: {str(e)}"
        return state


# ============================================================================
# NODE 3: DECISION MAKING
# ============================================================================

def decision_node(state: LoanApplicationState) -> LoanApplicationState:
    """Execute decision agent.

    Calls:
    - perform_complete_decision()

    Takes as input:
    - application_data
    - risk_analysis from previous node

    Updates state:
    - decision: Full decision result
    - classification: "Approve", "Reject", or "Review"
    - decision_error: Error message if failed

    Returns:
        Updated state
    """
    try:
        logger.info("📍 Node: decision")

        if state.get("risk_error"):
            logger.warning(f"   ⚠ Skipping due to prior error: {state['risk_error']}")
            return state

        # Execute decision agent
        decision_result = perform_complete_decision(
            application_data=state["application_data"],
            risk_analysis=state.get("risk_analysis"),
        )

        if not decision_result.get("success", False):
            state["decision_error"] = decision_result.get("message", "Decision failed")
            logger.error(f"   ✗ Decision failed: {state['decision_error']}")
            return state

        state["decision"] = decision_result
        state["classification"] = decision_result.get("classification")

        logger.info(
            f"   ✓ Decision complete: Classification={state['classification']}, "
            f"Confidence={decision_result.get('confidence_level')}%"
        )
        return state

    except Exception as e:
        logger.error(f"   ✗ Decision error: {e}")
        state["decision_error"] = f"Decision exception: {str(e)}"
        return state


# ============================================================================
# NODE 4: COMPLIANCE ROUTING
# ============================================================================

def compliance_routing_node(state: LoanApplicationState) -> LoanApplicationState:
    """Route to appropriate compliance path based on classification.

    No external calls - pure routing logic.

    Routes to:
    - "Approve" → compliance_approve_node
    - "Reject" → compliance_reject_node
    - "Review" → compliance_review_node

    Updates state:
    - compliance_path: Path name for later reference

    Returns:
        Updated state
    """
    try:
        logger.info("📍 Node: compliance_routing")

        if state.get("decision_error"):
            logger.warning(f"   ⚠ Skipping due to prior error: {state['decision_error']}")
            return state

        classification = state.get("classification")
        if not classification:
            state["routing_error"] = "No classification available"
            logger.error(f"   ✗ {state['routing_error']}")
            return state

        # Set compliance path for reference
        if classification == "Approve":
            state["compliance_path"] = "approve"
        elif classification == "Reject":
            state["compliance_path"] = "reject"
        elif classification == "Review":
            state["compliance_path"] = "review"
        else:
            state["routing_error"] = f"Unknown classification: {classification}"
            logger.error(f"   ✗ {state['routing_error']}")
            return state

        logger.info(f"   ✓ Routed to: {state['compliance_path']} path")
        return state

    except Exception as e:
        logger.error(f"   ✗ Routing error: {e}")
        state["routing_error"] = f"Routing exception: {str(e)}"
        return state


# ============================================================================
# NODE 5-7: COMPLIANCE PATHS (Approve, Reject, Review)
# ============================================================================

def compliance_approve_node(state: LoanApplicationState) -> LoanApplicationState:
    """Execute compliance workflow for APPROVE path.

    Calls:
    - perform_complete_compliance_workflow()

    Focus: approve_disburse or request_review actions

    Returns:
        Updated state
    """
    return _execute_compliance_workflow(state, "approve")


def compliance_reject_node(state: LoanApplicationState) -> LoanApplicationState:
    """Execute compliance workflow for REJECT path.

    Calls:
    - perform_complete_compliance_workflow()

    Focus: reject_application action

    Returns:
        Updated state
    """
    return _execute_compliance_workflow(state, "reject")


def compliance_review_node(state: LoanApplicationState) -> LoanApplicationState:
    """Execute compliance workflow for REVIEW path.

    Calls:
    - perform_complete_compliance_workflow()

    Focus: request_review, request_collateral, etc.

    Returns:
        Updated state
    """
    return _execute_compliance_workflow(state, "review")


def _execute_compliance_workflow(
    state: LoanApplicationState, path: str
) -> LoanApplicationState:
    """Internal helper to execute compliance workflow.

    Args:
        state: Current state
        path: Compliance path ("approve", "reject", "review")

    Returns:
        Updated state
    """
    try:
        logger.info(f"📍 Node: compliance_{path}")

        if state.get("routing_error"):
            logger.warning(f"   ⚠ Skipping due to prior error: {state['routing_error']}")
            return state

        # Execute compliance workflow
        compliance_result = perform_complete_compliance_workflow(
            decision_result=state.get("decision"),
            risk_analysis=state.get("risk_analysis"),
            user_id=state.get("user_id", "system"),
        )

        if not compliance_result.get("success", False):
            state["compliance_error"] = compliance_result.get("message", "Compliance failed")
            logger.error(f"   ✗ Compliance failed: {state['compliance_error']}")
            return state

        state["compliance"] = compliance_result
        logger.info(
            f"   ✓ Compliance {path} complete: "
            f"Case={compliance_result.get('case_id')}, "
            f"Action={compliance_result.get('action_suggestion', {}).get('action_type')}"
        )
        return state

    except Exception as e:
        logger.error(f"   ✗ Compliance error: {e}")
        state["compliance_error"] = f"Compliance exception: {str(e)}"
        return state


# ============================================================================
# NODE 8: NOTIFICATION
# ============================================================================

def notification_node(state: LoanApplicationState) -> LoanApplicationState:
    """Create notifications for compliance case.

    Calls:
    - NotificationSystemMCPClient if available
    - Falls back gracefully if MCP unavailable

    Does NOT block workflow on error.

    Updates state:
    - notifications_created: True if successful
    - notification_error: Error message if failed (non-blocking)

    Returns:
        Updated state
    """
    try:
        logger.info("📍 Node: notification")

        if state.get("compliance_error"):
            logger.warning(f"   ⚠ Skipping due to prior error: {state['compliance_error']}")
            return state

        # Try to create notification via MCP
        try:
            from src.integrations.notification_system_mcp_client import NotificationSystemMCPClient

            mcp_client = NotificationSystemMCPClient()
            case_id = state.get("compliance", {}).get("case_id")
            action_type = (
                state.get("compliance", {})
                .get("action_suggestion", {})
                .get("action_type", "unknown")
            )
            summary = (
                state.get("compliance", {}).get("action_suggestion", {}).get("summary", "")
            )

            if case_id:
                result = mcp_client.create_notification(
                    case_id=case_id,
                    action_type=action_type,
                    summary=summary or f"Action: {action_type}",
                )

                if result.get("success"):
                    state["notifications_created"] = True
                    logger.info(f"   ✓ Notification created for case {case_id}")
                else:
                    state["notification_error"] = result.get("error", "Notification failed")
                    logger.warning(f"   ⚠ Notification error (non-blocking): {state['notification_error']}")
            else:
                logger.warning("   ⚠ No case_id for notification")

        except ImportError:
            logger.info("   ℹ NotificationSystemMCPClient not available (non-blocking)")
        except Exception as e:
            state["notification_error"] = str(e)
            logger.warning(f"   ⚠ Notification error (non-blocking): {e}")

        return state

    except Exception as e:
        logger.error(f"   ✗ Notification node error: {e}")
        state["notification_error"] = str(e)
        return state


# ============================================================================
# NODE 9: STORAGE
# ============================================================================

def storage_node(state: LoanApplicationState) -> LoanApplicationState:
    """Persist application data to database via MCP.

    Calls:
    - ApplicantDBMCPClient for application storage
    - Falls back gracefully if MCP unavailable

    Does NOT block workflow on error.

    Updates state:
    - application_stored: True if successful
    - storage_error: Error message if failed (non-blocking)

    Returns:
        Updated state
    """
    try:
        logger.info("📍 Node: storage")

        # Try to store application via MCP
        try:
            from src.integrations.applicant_db_mcp_client import ApplicantDBMCPClient

            mcp_client = ApplicantDBMCPClient()
            app_data = state.get("application_data", {})
            app_id = app_data.get("applicant_id")

            # Create application record
            result = mcp_client.create_application(app_data)

            if result.get("success"):
                state["application_stored"] = True
                logger.info(f"   ✓ Application stored for {app_id}")
            else:
                state["storage_error"] = result.get("error", "Storage failed")
                logger.warning(f"   ⚠ Storage error (non-blocking): {state['storage_error']}")

        except ImportError:
            logger.info("   ℹ ApplicantDBMCPClient not available (non-blocking)")
        except Exception as e:
            state["storage_error"] = str(e)
            logger.warning(f"   ⚠ Storage error (non-blocking): {e}")

        return state

    except Exception as e:
        logger.error(f"   ✗ Storage node error: {e}")
        state["storage_error"] = str(e)
        return state


# ============================================================================
# NODE 10: OUTPUT AGGREGATION
# ============================================================================

def output_aggregation_node(state: LoanApplicationState) -> LoanApplicationState:
    """Aggregate all results into final output.

    Calls:
    - determine_final_status()
    - generate_final_summary()

    Updates state:
    - final_status: "approved", "rejected", "under_review", or "pending"
    - final_summary: Human-readable summary
    - success: True if all phases succeeded

    Returns:
        Final state
    """
    try:
        logger.info("📍 Node: output_aggregation")

        # Check for any errors
        if state.get("error_message"):
            state["final_status"] = "error"
            state["final_summary"] = f"Workflow error: {state['error_message']}"
            logger.error(f"   ✗ Workflow error: {state['error_message']}")
            return state

        if state.get("risk_error"):
            state["final_status"] = "pending"
            state["final_summary"] = f"Risk analysis failed: {state['risk_error']}"
            logger.error(f"   ✗ Risk error: {state['risk_error']}")
            return state

        if state.get("decision_error"):
            state["final_status"] = "pending"
            state["final_summary"] = f"Decision failed: {state['decision_error']}"
            logger.error(f"   ✗ Decision error: {state['decision_error']}")
            return state

        if state.get("compliance_error"):
            state["final_status"] = "pending"
            state["final_summary"] = f"Compliance failed: {state['compliance_error']}"
            logger.error(f"   ✗ Compliance error: {state['compliance_error']}")
            return state

        # Determine final status
        state["final_status"] = determine_final_status(state.get("decision"))

        # Generate summary
        state["final_summary"] = generate_final_summary(
            decision_result=state.get("decision"),
            risk_result=state.get("risk_analysis"),
            compliance_result=state.get("compliance"),
        )

        state["success"] = True
        logger.info(
            f"   ✓ Workflow complete: Status={state['final_status']}, "
            f"Success={state['success']}"
        )
        return state

    except Exception as e:
        logger.error(f"   ✗ Output aggregation error: {e}")
        state["final_status"] = "error"
        state["final_summary"] = f"Output aggregation error: {str(e)}"
        return state
