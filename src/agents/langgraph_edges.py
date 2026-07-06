"""LangGraph Conditional Edge Functions - Routing logic for workflow"""

import logging
from typing import Literal

from src.agents.langgraph_state import LoanApplicationState

logger = logging.getLogger(__name__)


# ============================================================================
# EDGE 1: INPUT VALIDATION → RISK ANALYSIS
# ============================================================================

def route_after_input_validation(state: LoanApplicationState) -> Literal["risk_analysis", "output"]:
    """Route based on input validation success.

    If input validation succeeded (no error_message):
        → risk_analysis_node
    Else:
        → output_aggregation_node (error path)

    Args:
        state: Current workflow state

    Returns:
        Next node name: "risk_analysis" or "output"
    """
    if state.get("error_message"):
        logger.debug("   ➜ Error in input validation, routing to output")
        return "output"
    logger.debug("   ➜ Input valid, routing to risk_analysis")
    return "risk_analysis"


# ============================================================================
# EDGE 2: RISK ANALYSIS → DECISION
# ============================================================================

def route_after_risk_analysis(state: LoanApplicationState) -> Literal["decision", "output"]:
    """Route based on risk analysis success.

    If risk analysis succeeded (no risk_error):
        → decision_node
    Else:
        → output_aggregation_node (error path)

    Args:
        state: Current workflow state

    Returns:
        Next node name: "decision" or "output"
    """
    if state.get("risk_error"):
        logger.debug(f"   ➜ Risk error detected, routing to output")
        return "output"
    logger.debug("   ➜ Risk analysis success, routing to decision")
    return "decision"


# ============================================================================
# EDGE 3: DECISION → COMPLIANCE ROUTING
# ============================================================================

def route_after_decision(state: LoanApplicationState) -> Literal["compliance_routing", "output"]:
    """Route based on decision success.

    If decision succeeded (no decision_error):
        → compliance_routing_node
    Else:
        → output_aggregation_node (error path)

    Args:
        state: Current workflow state

    Returns:
        Next node name: "compliance_routing" or "output"
    """
    if state.get("decision_error"):
        logger.debug(f"   ➜ Decision error detected, routing to output")
        return "output"
    logger.debug("   ➜ Decision success, routing to compliance_routing")
    return "compliance_routing"


# ============================================================================
# EDGE 4: COMPLIANCE ROUTING → APPROVAL/REJECTION/REVIEW PATHS
# ============================================================================

def route_on_classification(
    state: LoanApplicationState
) -> Literal["compliance_approve", "compliance_reject", "compliance_review"]:
    """Route to compliance path based on classification.

    Classification → Compliance Path:
    - "Approve" → compliance_approve_node
    - "Reject" → compliance_reject_node
    - "Review" → compliance_review_node

    Args:
        state: Current workflow state

    Returns:
        Next node name: "compliance_approve", "compliance_reject", or "compliance_review"
    """
    classification = state.get("classification")

    if classification == "Approve":
        logger.debug("   ➜ Classification: Approve, routing to compliance_approve")
        return "compliance_approve"
    elif classification == "Reject":
        logger.debug("   ➜ Classification: Reject, routing to compliance_reject")
        return "compliance_reject"
    elif classification == "Review":
        logger.debug("   ➜ Classification: Review, routing to compliance_review")
        return "compliance_review"
    else:
        logger.warning(f"   ⚠ Unknown classification: {classification}, defaulting to Review")
        return "compliance_review"


# ============================================================================
# EDGE 5: COMPLIANCE PATHS → NOTIFICATION
# ============================================================================

def always_to_notification(state: LoanApplicationState) -> Literal["notification"]:
    """Always route to notification from any compliance path.

    All compliance paths converge to notification_node.
    Handles errors gracefully (non-blocking).

    Args:
        state: Current workflow state

    Returns:
        Always "notification"
    """
    logger.debug("   ➜ Compliance path complete, routing to notification")
    return "notification"


# ============================================================================
# EDGE 6: NOTIFICATION → STORAGE
# ============================================================================

def always_to_storage(state: LoanApplicationState) -> Literal["storage"]:
    """Always route to storage from notification.

    Notification is non-blocking, so we always proceed to storage.

    Args:
        state: Current workflow state

    Returns:
        Always "storage"
    """
    logger.debug("   ➜ Notification complete, routing to storage")
    return "storage"


# ============================================================================
# EDGE 7: STORAGE → OUTPUT (END)
# ============================================================================

def always_to_output(state: LoanApplicationState) -> Literal["output"]:
    """Always route to output aggregation from storage.

    Storage is non-blocking, so we always proceed to output (END).

    Args:
        state: Current workflow state

    Returns:
        Always "output"
    """
    logger.debug("   ➜ Storage complete, routing to output (END)")
    return "output"
