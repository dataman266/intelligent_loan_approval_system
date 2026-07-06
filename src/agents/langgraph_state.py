"""LangGraph State Definitions - Typed state for loan workflow"""

from typing import TypedDict, List, Dict, Any, Optional
from datetime import datetime


class LoanApplicationState(TypedDict, total=False):
    """Complete state for loan application workflow.

    Accumulates data through each phase of processing:
    1. Input validation
    2. Risk analysis
    3. Decision making
    4. Compliance routing
    5. Notifications
    6. Storage
    7. Output aggregation
    """

    # ============== INPUT PHASE ==============
    application_data: Dict[str, Any]
    user_id: str
    workflow_timestamp: str
    input_error: Optional[str]

    # ============== RISK ANALYSIS PHASE ==============
    risk_analysis: Optional[Dict[str, Any]]
    risk_error: Optional[str]

    # ============== DECISION PHASE ==============
    decision: Optional[Dict[str, Any]]
    decision_error: Optional[str]

    # ============== ROUTING FLAG ==============
    classification: Optional[str]  # "Approve", "Reject", "Review"
    routing_error: Optional[str]

    # ============== COMPLIANCE ROUTING & EXECUTION ==============
    compliance: Optional[Dict[str, Any]]
    compliance_error: Optional[str]
    compliance_path: Optional[str]  # "approve", "reject", "review"

    # ============== NOTIFICATIONS ==============
    notifications_created: bool
    notification_error: Optional[str]

    # ============== STORAGE ==============
    application_stored: bool
    storage_error: Optional[str]

    # ============== FINAL OUTPUT ==============
    final_status: Optional[str]
    final_summary: Optional[str]
    success: bool
    error_message: Optional[str]


def create_initial_state(
    application_data: Dict[str, Any],
    user_id: str = "system"
) -> LoanApplicationState:
    """Create initial state for workflow execution.

    Args:
        application_data: Loan application data from user/API
        user_id: User ID for audit trail

    Returns:
        Initialized LoanApplicationState
    """
    return {
        # Input
        "application_data": application_data,
        "user_id": user_id,
        "workflow_timestamp": datetime.now().isoformat(),
        "input_error": None,

        # Risk Analysis
        "risk_analysis": None,
        "risk_error": None,

        # Decision
        "decision": None,
        "decision_error": None,

        # Routing
        "classification": None,
        "routing_error": None,

        # Compliance
        "compliance": None,
        "compliance_error": None,
        "compliance_path": None,

        # Notifications
        "notifications_created": False,
        "notification_error": None,

        # Storage
        "application_stored": False,
        "storage_error": None,

        # Output
        "final_status": None,
        "final_summary": None,
        "success": False,
        "error_message": None,
    }


def validate_state_phase(state: LoanApplicationState, phase: str) -> tuple[bool, Optional[str]]:
    """Validate that state is ready for a phase.

    Args:
        state: Current workflow state
        phase: Phase name ("risk", "decision", "compliance", "notification", "storage", "output")

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = {
        "input": ["application_data", "user_id"],
        "risk": ["application_data"],
        "decision": ["application_data", "risk_analysis"],
        "routing": ["decision", "classification"],
        "compliance": ["decision", "classification"],
        "notification": ["compliance"],
        "storage": ["compliance"],
        "output": ["risk_analysis", "decision", "compliance"],
    }

    if phase not in required_fields:
        return False, f"Unknown phase: {phase}"

    for field in required_fields[phase]:
        if field not in state or state[field] is None:
            return False, f"Missing required field for {phase}: {field}"

    return True, None


def get_state_summary(state: LoanApplicationState) -> Dict[str, Any]:
    """Get summary of current state for logging/debugging.

    Args:
        state: Current workflow state

    Returns:
        Dictionary with state summary
    """
    return {
        "application_id": state.get("application_data", {}).get("application_id"),
        "workflow_timestamp": state.get("workflow_timestamp"),
        "risk_analysis": "✓" if state.get("risk_analysis") else "✗",
        "decision": "✓" if state.get("decision") else "✗",
        "classification": state.get("classification"),
        "compliance": "✓" if state.get("compliance") else "✗",
        "notifications_created": state.get("notifications_created", False),
        "application_stored": state.get("application_stored", False),
        "success": state.get("success", False),
        "error_message": state.get("error_message"),
    }
