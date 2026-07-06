"""LangGraph Orchestrator - Main workflow graph construction and execution"""

import logging
from datetime import datetime
from typing import Any, Dict, Optional

from langgraph.graph import StateGraph, END

from src.agents.langgraph_state import LoanApplicationState, create_initial_state
from src.agents.langgraph_nodes import (
    input_validation_node,
    risk_analysis_node,
    decision_node,
    compliance_routing_node,
    compliance_approve_node,
    compliance_reject_node,
    compliance_review_node,
    notification_node,
    storage_node,
    output_aggregation_node,
)
from src.agents.langgraph_edges import (
    route_after_input_validation,
    route_after_risk_analysis,
    route_after_decision,
    route_on_classification,
    always_to_notification,
    always_to_storage,
    always_to_output,
)

logger = logging.getLogger(__name__)


# ============================================================================
# GRAPH CONSTRUCTION
# ============================================================================

def create_loan_workflow_graph() -> Any:
    """Create LangGraph StateGraph for loan approval workflow.

    Constructs a state machine with 10 nodes and 7 conditional/static edges:

    Nodes:
    1. input - Validate and prepare input state
    2. risk_analysis - Execute risk analysis agent
    3. decision - Execute decision agent
    4. compliance_routing - Route based on classification
    5. compliance_approve - Compliance workflow for approval
    6. compliance_reject - Compliance workflow for rejection
    7. compliance_review - Compliance workflow for manual review
    8. notification - Create notifications via MCP
    9. storage - Persist data via MCP
    10. output - Aggregate results

    Edges:
    - input → [risk_analysis | output]  (conditional on validation)
    - risk_analysis → [decision | output]  (conditional on risk_error)
    - decision → [compliance_routing | output]  (conditional on decision_error)
    - compliance_routing → [approve | reject | review]  (conditional on classification)
    - approve/reject/review → notification  (converge)
    - notification → storage  (always)
    - storage → output  (END)

    Returns:
        Compiled StateGraph runnable
    """
    # Create graph with typed state
    workflow = StateGraph(LoanApplicationState)

    # ========== Add Nodes ==========
    workflow.add_node("input", input_validation_node)
    workflow.add_node("risk_analysis", risk_analysis_node)
    workflow.add_node("decision", decision_node)
    workflow.add_node("compliance_routing", compliance_routing_node)
    workflow.add_node("compliance_approve", compliance_approve_node)
    workflow.add_node("compliance_reject", compliance_reject_node)
    workflow.add_node("compliance_review", compliance_review_node)
    workflow.add_node("notification", notification_node)
    workflow.add_node("storage", storage_node)
    workflow.add_node("output", output_aggregation_node)

    # ========== Add Conditional Edges ==========

    # Input validation → Risk Analysis or Output
    workflow.add_conditional_edges(
        "input",
        route_after_input_validation,
        {
            "risk_analysis": "risk_analysis",
            "output": "output",
        },
    )

    # Risk Analysis → Decision or Output
    workflow.add_conditional_edges(
        "risk_analysis",
        route_after_risk_analysis,
        {
            "decision": "decision",
            "output": "output",
        },
    )

    # Decision → Compliance Routing or Output
    workflow.add_conditional_edges(
        "decision",
        route_after_decision,
        {
            "compliance_routing": "compliance_routing",
            "output": "output",
        },
    )

    # Compliance Routing → Approve/Reject/Review paths
    workflow.add_conditional_edges(
        "compliance_routing",
        route_on_classification,
        {
            "compliance_approve": "compliance_approve",
            "compliance_reject": "compliance_reject",
            "compliance_review": "compliance_review",
        },
    )

    # ========== Add Static Edges ==========

    # All compliance paths → Notification
    workflow.add_edge("compliance_approve", "notification")
    workflow.add_edge("compliance_reject", "notification")
    workflow.add_edge("compliance_review", "notification")

    # Notification → Storage
    workflow.add_edge("notification", "storage")

    # Storage → Output (END)
    workflow.add_edge("storage", "output")
    workflow.add_edge("output", END)

    # ========== Set Entry Point ==========
    workflow.set_entry_point("input")

    # ========== Compile ==========
    return workflow.compile()


# ============================================================================
# EXECUTION FUNCTIONS
# ============================================================================

def execute_complete_loan_workflow_langgraph(
    application_data: Dict[str, Any],
    user_id: str = "system"
) -> Dict[str, Any]:
    """Execute loan workflow using LangGraph orchestration.

    Main entry point for loan application processing.
    Replaces the sequential orchestrator with graph-based execution.

    Args:
        application_data: Loan application data dictionary
        user_id: User ID for audit trail

    Returns:
        Dictionary with:
        - success: Boolean indicating overall success
        - workflow_timestamp: Workflow execution timestamp
        - application_id: Application identifier
        - application_data: Original application data
        - risk_analysis: Risk analysis result
        - decision: Decision result
        - compliance: Compliance result
        - status: Final status (approved/rejected/under_review/pending/error)
        - summary: Human-readable summary
        - key_metrics: Aggregated metrics
    """
    try:
        logger.info("=" * 80)
        logger.info("🚀 STARTING LANGGRAPH LOAN WORKFLOW EXECUTION")
        logger.info("=" * 80)

        # Create graph
        app = create_loan_workflow_graph()

        # Initialize state
        initial_state = create_initial_state(application_data, user_id)

        logger.info(f"📋 Initial State Created")
        logger.info(f"   - Application ID: {application_data.get('application_id')}")
        logger.info(f"   - Applicant ID: {application_data.get('applicant_id')}")
        logger.info(f"   - Timestamp: {initial_state.get('workflow_timestamp')}")

        # Execute graph
        logger.info("\n🔄 EXECUTING WORKFLOW GRAPH...")
        final_state = app.invoke(initial_state)

        logger.info("\n" + "=" * 80)
        logger.info("✅ LANGGRAPH WORKFLOW EXECUTION COMPLETE")
        logger.info("=" * 80)

        # Prepare orchestrated result
        result = {
            "success": final_state.get("success", False),
            "workflow_timestamp": final_state.get("workflow_timestamp"),
            "application_id": application_data.get("application_id"),
            "applicant_id": application_data.get("applicant_id"),
            "application_data": application_data,
            "risk_analysis": final_state.get("risk_analysis"),
            "decision": final_state.get("decision"),
            "compliance": final_state.get("compliance"),
            "status": final_state.get("final_status", "pending"),
            "summary": final_state.get("final_summary", "Workflow processing complete"),
            "key_metrics": {
                "approval_score": (
                    final_state.get("decision", {}).get("approval_score")
                    if final_state.get("decision")
                    else None
                ),
                "confidence_level": (
                    final_state.get("decision", {}).get("confidence_level")
                    if final_state.get("decision")
                    else None
                ),
                "risk_score": (
                    final_state.get("risk_analysis", {}).get("risk_score")
                    if final_state.get("risk_analysis")
                    else None
                ),
                "risk_level": (
                    final_state.get("risk_analysis", {}).get("overall_risk_level")
                    if final_state.get("risk_analysis")
                    else None
                ),
                "key_factors": (
                    final_state.get("decision", {}).get("key_factors", [])
                    if final_state.get("decision")
                    else []
                ),
                "compliance_action": (
                    final_state.get("compliance", {})
                    .get("action_suggestion", {})
                    .get("action_type")
                    if final_state.get("compliance")
                    else None
                ),
                "required_verifications": (
                    final_state.get("compliance", {}).get("required_verifications", [])
                    if final_state.get("compliance")
                    else []
                ),
                "notifications_created": final_state.get("notifications_created", False),
                "application_stored": final_state.get("application_stored", False),
            },
        }

        logger.info(f"\n📊 Final Result Summary:")
        logger.info(f"   - Status: {result['status']}")
        logger.info(f"   - Success: {result['success']}")
        logger.info(f"   - Risk Score: {result['key_metrics']['risk_score']}")
        logger.info(f"   - Approval Score: {result['key_metrics']['approval_score']}")
        logger.info(f"   - Compliance Action: {result['key_metrics']['compliance_action']}")

        return result

    except Exception as e:
        logger.error(f"\n❌ WORKFLOW EXECUTION FAILED: {e}", exc_info=True)
        return {
            "success": False,
            "workflow_timestamp": datetime.now().isoformat(),
            "application_id": application_data.get("application_id"),
            "applicant_id": application_data.get("applicant_id"),
            "application_data": application_data,
            "status": "error",
            "summary": f"Workflow execution error: {str(e)}",
            "error": str(e),
        }


def execute_workflow_with_streaming(
    application_data: Dict[str, Any],
    user_id: str = "system",
    verbose: bool = True
) -> Dict[str, Any]:
    """Execute workflow with streaming output for debugging.

    Useful for detailed tracing and debugging of workflow execution.

    Args:
        application_data: Loan application data dictionary
        user_id: User ID for audit trail
        verbose: Print execution details

    Returns:
        Final state dictionary
    """
    try:
        app = create_loan_workflow_graph()
        initial_state = create_initial_state(application_data, user_id)

        if verbose:
            logger.info("=" * 80)
            logger.info("🔄 STREAMING WORKFLOW EXECUTION")
            logger.info("=" * 80)

        final_state = None
        for output in app.stream(initial_state):
            node_name = list(output.keys())[0]
            state_update = output[node_name]

            if verbose:
                logger.info(f"\n📍 Node executed: {node_name}")
                if state_update:
                    logger.debug(f"   State keys updated: {list(state_update.keys())}")

            final_state = state_update

        if verbose:
            logger.info("\n" + "=" * 80)
            logger.info("✅ STREAMING WORKFLOW COMPLETE")
            logger.info("=" * 80)

        # Prepare result from final state
        return {
            "success": final_state.get("success", False),
            "workflow_timestamp": final_state.get("workflow_timestamp"),
            "application_id": application_data.get("application_id"),
            "status": final_state.get("final_status", "pending"),
            "summary": final_state.get("final_summary", "Workflow processing complete"),
        }

    except Exception as e:
        logger.error(f"Streaming workflow failed: {e}", exc_info=True)
        return {
            "success": False,
            "status": "error",
            "summary": f"Workflow error: {str(e)}",
            "error": str(e),
        }
