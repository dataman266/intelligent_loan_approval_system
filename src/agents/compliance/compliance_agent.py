"""
Compliance & Action Orchestrator Agent

Orchestrates the compliance workflow by analyzing decisions,
generating action suggestions, managing cases, and creating notifications.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
from src.agents.compliance.compliance_calculations import (
    determine_action_needed,
    apply_compliance_rules,
    identify_required_verifications,
    generate_case_workflow,
    calculate_action_priority,
    create_action_suggestion,
    analyze_compliance
)
from src.agents.compliance.compliance_schemas import (
    ComplianceCase,
    ActionSuggestion,
    Notification,
    NotificationDetail,
    CaseStatus,
    ComplianceAnalysis,
    ActionExecutionResult,
    CaseNotificationSummary
)


def analyze_compliance_workflow(
    decision_result: Dict[str, Any],
    risk_analysis: Dict[str, Any]
) -> ComplianceAnalysis:
    """
    Analyze decision for compliance workflow.

    Args:
        decision_result: Complete decision result from decision agent
        risk_analysis: Risk analysis result

    Returns:
        Complete compliance analysis
    """
    analysis = analyze_compliance(decision_result, risk_analysis)
    analysis["timestamp"] = datetime.now().isoformat()

    return ComplianceAnalysis(
        application_id=analysis["application_id"],
        classification=analysis["classification"],
        action_suggestion=ActionSuggestion(**analysis["action_suggestion"]),
        compliance_ready=analysis["compliance_ready"],
        timestamp=analysis["timestamp"]
    )


def generate_action_suggestions(
    compliance_analysis: ComplianceAnalysis
) -> List[Dict[str, Any]]:
    """
    Generate action suggestions for UI display.

    Args:
        compliance_analysis: Compliance analysis result

    Returns:
        List of action suggestions formatted for UI
    """
    suggestion = compliance_analysis.action_suggestion

    return [{
        "suggestion_id": str(uuid.uuid4()),
        "application_id": suggestion.application_id,
        "action_type": suggestion.action_type,
        "action_label": suggestion.action_type.replace("_", " ").title(),
        "reason": suggestion.reason,
        "priority": suggestion.priority,
        "priority_badge": _get_priority_badge(suggestion.priority),
        "summary": suggestion.summary,
        "confidence_level": f"{suggestion.confidence_level:.0f}%",
        "risk_score": f"{suggestion.risk_score:.0f}/100",
        "workflow_steps": len(suggestion.workflow),
        "required_verifications": len(suggestion.required_verifications),
        "recommendation": f"Recommend {suggestion.action_type.replace('_', ' ').lower()} action",
        "requires_confirmation": suggestion.requires_manual_approval,
        "can_proceed": True
    }]


def create_compliance_case(
    decision_result: Dict[str, Any],
    action_suggestion: ActionSuggestion,
    user_id: str = "system"
) -> ComplianceCase:
    """
    Create compliance case from action suggestion.

    Args:
        decision_result: Decision result
        action_suggestion: Generated action suggestion
        user_id: User creating the case

    Returns:
        ComplianceCase record
    """
    case_id = f"CASE-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"

    case = ComplianceCase(
        application_id=decision_result.get("application_id"),
        case_id=case_id,
        classification=action_suggestion.classification,
        status="pending",
        action_type=action_suggestion.action_type,
        priority=action_suggestion.priority,
        created_by=user_id,
        created_at=datetime.now()
    )

    return case


def execute_action(
    case_id: str,
    action_type: str,
    parameters: Dict[str, Any],
    user_id: str = "system"
) -> ActionExecutionResult:
    """
    Execute a compliance action (manual or automated).

    Args:
        case_id: Case ID
        action_type: Type of action
        parameters: Action parameters
        user_id: User executing action

    Returns:
        Execution result
    """
    success = True
    errors = []
    next_step = None
    message = f"Action {action_type} initiated"

    # Validate action parameters
    if not case_id or not action_type:
        success = False
        errors.append("Missing case_id or action_type")
        message = "Action execution failed: missing parameters"

    # Determine next step based on action
    if success:
        if action_type == "approve_disburse":
            next_step = "Process fund disbursement"
        elif action_type == "reject_application":
            next_step = "Send rejection notification"
        elif action_type == "request_review":
            next_step = "Route to underwriting queue"
        elif action_type == "request_collateral":
            next_step = "Send collateral request to applicant"
        elif action_type == "request_income_verification":
            next_step = "Send document request"
        else:
            next_step = "Complete action execution"

    return ActionExecutionResult(
        case_id=case_id,
        action_type=action_type,
        success=success,
        message=message,
        executed_at=datetime.now(),
        next_step=next_step,
        errors=errors
    )


def send_notification(
    case: ComplianceCase,
    action_type: str,
    summary: str
) -> NotificationDetail:
    """
    Create notification for action.

    Args:
        case: Compliance case
        action_type: Action type
        summary: Notification summary

    Returns:
        Notification detail for UI display
    """
    notification_id = f"NOTIF-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8].upper()}"
    timestamp = datetime.now()

    notification = NotificationDetail(
        notification_id=notification_id,
        case_id=case.case_id,
        timestamp=timestamp,
        summary=summary,
        action_type=action_type,
        status="sent",
        priority=case.priority
    )

    return notification


def perform_complete_compliance_workflow(
    decision_result: Dict[str, Any],
    risk_analysis: Dict[str, Any],
    user_id: str = "system"
) -> Dict[str, Any]:
    """
    Master orchestration function: execute complete compliance workflow.

    Args:
        decision_result: Loan decision result
        risk_analysis: Risk analysis result
        user_id: User ID for audit trail

    Returns:
        Complete compliance workflow result
    """
    # Step 1: Analyze compliance
    compliance_analysis = analyze_compliance_workflow(decision_result, risk_analysis)

    # Step 2: Generate action suggestions
    suggestions = generate_action_suggestions(compliance_analysis)

    # Step 3: Create compliance case
    case = create_compliance_case(
        decision_result,
        compliance_analysis.action_suggestion,
        user_id
    )

    # Step 4: Generate case workflow
    case_workflow = compliance_analysis.action_suggestion.workflow

    # Step 5: Calculate progress
    workflow_progress = 0.0  # Pending execution

    result = {
        "application_id": decision_result.get("application_id"),
        "case_id": case.case_id,
        "case_status": "pending",
        "classification": compliance_analysis.classification,
        "action_suggestion": {
            "action_type": compliance_analysis.action_suggestion.action_type,
            "reason": compliance_analysis.action_suggestion.reason,
            "priority": compliance_analysis.action_suggestion.priority,
            "summary": compliance_analysis.action_suggestion.summary
        },
        "suggested_actions": suggestions,
        "required_verifications": [
            {
                "step_id": v.step_id,
                "name": v.name,
                "description": v.description,
                "required": v.required
            }
            for v in compliance_analysis.action_suggestion.required_verifications
        ],
        "workflow": [
            {
                "step": w.step,
                "name": w.name,
                "description": w.description,
                "type": w.type
            }
            for w in case_workflow
        ],
        "workflow_progress": workflow_progress,
        "requires_manual_approval": True,
        "timestamp": datetime.now().isoformat(),
        "status": "awaiting_approval"
    }

    return result


def get_case_status(case_id: str) -> CaseStatus:
    """
    Get current status of a compliance case.

    Args:
        case_id: Case ID to query

    Returns:
        Current case status
    """
    # In production, this would query the database
    # For now, return placeholder structure
    return CaseStatus(
        case_id=case_id,
        application_id="APPL-UNKNOWN",
        status="pending",
        action_type="unknown",
        priority="medium",
        current_workflow_step=1,
        total_workflow_steps=5,
        workflow_progress_percentage=0.0,
        last_updated=datetime.now(),
        next_action="Awaiting manual approval",
        completion_estimate="Within 24 hours"
    )


def get_case_with_notifications(
    case_id: str,
    notifications: List[NotificationDetail] = None
) -> CaseNotificationSummary:
    """
    Get case status with latest notification.

    Args:
        case_id: Case ID
        notifications: Optional list of notifications for case

    Returns:
        Case summary with notification
    """
    if notifications is None:
        notifications = []

    latest_notification = notifications[0] if notifications else None

    return CaseNotificationSummary(
        case_id=case_id,
        application_id="APPL-UNKNOWN",
        status="pending",
        action_type="unknown",
        latest_notification=latest_notification,
        notification_count=len(notifications),
        workflow_progress=0.0
    )


def format_compliance_for_display(
    compliance_result: Dict[str, Any],
    notifications: List[NotificationDetail] = None
) -> Dict[str, Any]:
    """
    Format compliance result for Streamlit UI display.

    Args:
        compliance_result: Raw compliance result
        notifications: Optional notifications to include

    Returns:
        UI-formatted compliance data
    """
    if notifications is None:
        notifications = []

    return {
        "case_id": compliance_result.get("case_id"),
        "status": compliance_result.get("case_status"),
        "action_suggested": compliance_result.get("action_suggestion", {}).get("action_type"),
        "action_reason": compliance_result.get("action_suggestion", {}).get("reason"),
        "priority": compliance_result.get("action_suggestion", {}).get("priority"),
        "priority_badge": _get_priority_badge(compliance_result.get("action_suggestion", {}).get("priority", "medium")),
        "workflow_steps": len(compliance_result.get("workflow", [])),
        "current_step": 1,
        "progress_percentage": 0,
        "recommended_action": f"Confirm and execute: {compliance_result.get('action_suggestion', {}).get('summary')}",
        "verifications_needed": len(compliance_result.get("required_verifications", [])),
        "notifications": [
            {
                "notification_id": n.notification_id,
                "case_id": n.case_id,
                "timestamp": n.timestamp.isoformat() if n.timestamp else None,
                "timestamp_display": n.timestamp.strftime("%Y-%m-%d %H:%M:%S") if n.timestamp else "Unknown",
                "summary": n.summary,
                "action_type": n.action_type,
                "status": n.status
            }
            for n in notifications
        ],
        "notification_count": len(notifications),
        "awaiting_approval": True
    }


def _get_priority_badge(priority: str) -> Dict[str, str]:
    """Get badge styling for priority level."""
    badges = {
        "critical": {"color": "red", "icon": "🔴", "label": "CRITICAL"},
        "high": {"color": "orange", "icon": "🟠", "label": "HIGH"},
        "medium": {"color": "yellow", "icon": "🟡", "label": "MEDIUM"},
        "low": {"color": "green", "icon": "🟢", "label": "LOW"}
    }
    return badges.get(priority, badges["medium"])


def validate_action_execution(
    case_id: str,
    action_type: str,
    parameters: Dict[str, Any]
) -> tuple:
    """
    Validate action before execution.

    Args:
        case_id: Case ID
        action_type: Action type
        parameters: Action parameters

    Returns:
        Tuple of (is_valid: bool, errors: list)
    """
    errors = []

    if not case_id:
        errors.append("Case ID is required")
    if not action_type:
        errors.append("Action type is required")

    # Validate action-specific parameters
    if action_type == "approve_disburse":
        if "amount" not in parameters:
            errors.append("Disbursement amount is required")
    elif action_type == "request_collateral":
        if "collateral_type" not in parameters:
            errors.append("Collateral type is required")

    return (len(errors) == 0, errors)
