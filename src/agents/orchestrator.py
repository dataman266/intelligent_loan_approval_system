"""
Multi-Agent Orchestration Engine

Master orchestrator that coordinates the complete loan processing workflow by:
1. Invoking Risk Analysis Agent
2. Invoking Decision Agent with risk results
3. Invoking Compliance Agent with decision results
4. Aggregating all results into a comprehensive workflow response
"""

from typing import Dict, Any, Optional
from datetime import datetime
import json

from src.agents.risk.risk_calculations import perform_complete_risk_analysis
from src.agents.decision.decision_agent import perform_complete_decision
from src.agents.compliance.compliance_agent import perform_complete_compliance_workflow


def determine_final_status(decision_result: Dict[str, Any]) -> str:
    """
    Determine final application status from decision result.

    Args:
        decision_result: Decision agent output

    Returns:
        Final status string: pending, approved, rejected, under_review
    """
    classification = decision_result.get("classification", "Review")

    if classification.lower() == "approve":
        return "approved"
    elif classification.lower() == "reject":
        return "rejected"
    elif classification.lower() == "review":
        return "under_review"
    else:
        return "pending"


def generate_final_summary(
    decision_result: Dict[str, Any],
    risk_result: Dict[str, Any],
    compliance_result: Dict[str, Any]
) -> str:
    """
    Generate human-readable summary of complete workflow.

    Args:
        decision_result: Decision agent output
        risk_result: Risk analysis agent output
        compliance_result: Compliance agent output

    Returns:
        Summary string combining all key findings
    """
    decision = decision_result.get("classification", "Review")
    confidence = decision_result.get("confidence_level", 0)
    risk_score = risk_result.get("overall_risk_score", 0)
    compliance_action = compliance_result.get("action_suggestion", {}).get("action_label", "Review")

    summary = f"Loan Decision: {decision} (Confidence: {confidence:.0f}%) | "
    summary += f"Risk Level: {risk_score:.0f}/100 | "
    summary += f"Compliance Action: {compliance_action}"

    return summary


def execute_complete_loan_workflow(
    application_data: Dict[str, Any],
    user_id: str = "system"
) -> Dict[str, Any]:
    """
    Master orchestration function executing the complete multi-agent workflow.

    This is the core orchestration engine that:
    1. Calls Risk Analysis Agent
    2. Passes risk results to Decision Agent
    3. Passes decision results to Compliance Agent
    4. Aggregates all results
    5. Returns complete workflow output

    Args:
        application_data: Complete loan application data
        user_id: User initiating the workflow

    Returns:
        Comprehensive workflow result containing:
        - application_id, application_data
        - risk_analysis results
        - decision results
        - compliance results
        - final status
        - summary
        - workflow_timestamp
    """
    workflow_start = datetime.now()
    application_id = application_data.get("application_id", "UNKNOWN")

    try:
        # PHASE 1: Risk Analysis Agent
        # Analyzes financial and behavioral risk factors
        risk_result = perform_complete_risk_analysis(application_data)

        if not risk_result.get("success", True):
            return {
                "success": False,
                "error": "Risk analysis failed",
                "application_id": application_id,
                "status": "error"
            }

        # PHASE 2: Decision Agent
        # Synthesizes decision based on application data + risk analysis
        decision_result = perform_complete_decision(
            application_data,
            risk_result
        )

        if not decision_result.get("success", True):
            return {
                "success": False,
                "error": "Decision analysis failed",
                "application_id": application_id,
                "status": "error",
                "risk_analysis": risk_result
            }

        # PHASE 3: Compliance & Action Orchestrator
        # Determines compliance actions and verification workflow
        compliance_result = perform_complete_compliance_workflow(
            decision_result,
            risk_result,
            user_id=user_id
        )

        if not compliance_result.get("success", True):
            return {
                "success": False,
                "error": "Compliance workflow failed",
                "application_id": application_id,
                "status": "error",
                "risk_analysis": risk_result,
                "decision": decision_result
            }

        # PHASE 4: Aggregate all results
        # Combine all agent outputs into comprehensive workflow result
        final_status = determine_final_status(decision_result)
        final_summary = generate_final_summary(decision_result, risk_result, compliance_result)

        orchestrated_result = {
            "success": True,
            "workflow_timestamp": workflow_start.isoformat(),
            "application_id": application_id,
            "application_data": application_data,

            # All agent results included
            "risk_analysis": risk_result,
            "decision": decision_result,
            "compliance": compliance_result,

            # Final outputs
            "status": final_status,
            "summary": final_summary,

            # Key metrics for UI display
            "key_metrics": {
                "approval_score": decision_result.get("approval_score", 0),
                "confidence_level": decision_result.get("confidence_level", 0),
                "risk_score": risk_result.get("overall_risk_score", 0),
                "key_factors": decision_result.get("key_factors", []),
                "compliance_action": compliance_result.get("action_suggestion", {}).get("action_type"),
                "required_verifications": compliance_result.get("action_suggestion", {}).get("required_verifications", [])
            }
        }

        return orchestrated_result

    except Exception as e:
        return {
            "success": False,
            "error": f"Orchestration workflow error: {str(e)}",
            "application_id": application_id,
            "status": "error",
            "workflow_timestamp": workflow_start.isoformat()
        }


def orchestrate_with_logging(
    application_data: Dict[str, Any],
    user_id: str = "system",
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Execute complete workflow with detailed logging for debugging.

    Args:
        application_data: Loan application data
        user_id: User initiating workflow
        verbose: Enable detailed logging

    Returns:
        Orchestrated workflow result
    """
    if verbose:
        print(f"[Orchestrator] Starting workflow for application {application_data.get('application_id')}")
        print(f"[Orchestrator] Phase 1: Risk Analysis...")

    result = execute_complete_loan_workflow(application_data, user_id)

    if verbose:
        if result.get("success"):
            print(f"[Orchestrator] Phase 2: Decision Analysis...")
            print(f"[Orchestrator] Phase 3: Compliance Workflow...")
            print(f"[Orchestrator] Phase 4: Results Aggregated")
            print(f"[Orchestrator] Final Status: {result.get('status')}")
            print(f"[Orchestrator] Workflow completed successfully")
        else:
            print(f"[Orchestrator] Workflow failed: {result.get('error')}")

    return result


def validate_orchestrated_result(result: Dict[str, Any]) -> bool:
    """
    Validate that orchestrated result contains all required fields.

    Args:
        result: Orchestration output

    Returns:
        True if result is valid, False otherwise
    """
    required_fields = [
        "success",
        "application_id",
        "risk_analysis",
        "decision",
        "compliance",
        "status",
        "summary"
    ]

    for field in required_fields:
        if field not in result:
            return False

    return result.get("success", False)
