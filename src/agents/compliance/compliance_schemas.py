"""
Pydantic schemas for Compliance & Action Orchestrator

Type-safe validation models for compliance and notification data structures.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


class ComplianceCheck(BaseModel):
    """Individual compliance check result."""
    check_name: str = Field(..., description="Name of compliance check")
    status: str = Field(..., description="passed/failed/warning")
    description: str = Field(..., description="Check description")
    severity: Optional[str] = Field(None, description="critical/high/medium/low")
    remediation: Optional[str] = Field(None, description="How to remedy if failed")


class VerificationStep(BaseModel):
    """Required verification step."""
    step_id: str = Field(..., description="Unique step identifier")
    name: str = Field(..., description="Verification name")
    description: str = Field(..., description="What needs to be verified")
    required: bool = Field(True, description="Is this step required?")
    status: str = Field(default="pending", description="pending/completed/failed")
    completion_date: Optional[datetime] = None


class WorkflowStep(BaseModel):
    """Individual workflow step."""
    step: int = Field(..., description="Step number in sequence")
    name: str = Field(..., description="Step name")
    description: str = Field(..., description="Step description")
    type: str = Field(..., description="approval/verification/action/notification")
    status: str = Field(default="pending", description="pending/in_progress/completed/failed")
    verification_id: Optional[str] = Field(None, description="If verification step, the ID")


class ActionSuggestion(BaseModel):
    """Suggested action for manual approval."""
    application_id: str
    action_type: str = Field(..., description="Type of action to take")
    reason: str = Field(..., description="Why this action is recommended")
    priority: str = Field(..., description="critical/high/medium/low")
    classification: str = Field(..., description="Approve/Reject/Review")
    approval_score: float = Field(..., description="0-1 normalized score")
    confidence_level: float = Field(..., ge=0, le=100, description="0-100%")
    risk_score: float = Field(..., ge=0, le=100, description="0-100")
    compliance_checks: Dict[str, Any] = Field(..., description="Compliance checks")
    required_verifications: List[VerificationStep]
    workflow: List[WorkflowStep]
    summary: str = Field(..., description="Short summary for UI")
    requires_manual_approval: bool = Field(True, description="Requires human approval?")
    can_auto_execute: bool = Field(False, description="Can auto-execute?")


class ComplianceCase(BaseModel):
    """Compliance case record."""
    id: Optional[int] = None
    application_id: str = Field(..., description="Link to application")
    case_id: str = Field(..., unique=True, description="Unique case identifier")
    classification: str = Field(..., description="Approve/Reject/Review")
    status: str = Field(..., description="pending/in_progress/completed/escalated")
    action_type: str = Field(..., description="Action type being executed")
    priority: str = Field(..., description="critical/high/medium/low")
    created_by: Optional[str] = Field(None, description="User who created case")
    created_at: Optional[datetime] = None
    updated_timestamp: Optional[datetime] = None


class ComplianceAction(BaseModel):
    """Action execution record."""
    id: Optional[int] = None
    case_id: str = Field(..., description="Link to compliance case")
    action_type: str = Field(..., description="Type of action executed")
    status: str = Field(..., description="pending/in_progress/completed/failed")
    executed_by: Optional[str] = Field(None, description="User who executed")
    executed_at: Optional[datetime] = None
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Action parameters")
    result: Dict[str, Any] = Field(default_factory=dict, description="Action result")
    created_at: Optional[datetime] = None


class Notification(BaseModel):
    """Notification record for UI display."""
    id: Optional[int] = None
    notification_id: str = Field(..., unique=True, description="Unique notification ID")
    case_id: str = Field(..., description="Link to compliance case")
    action_type: str = Field(..., description="Type of action notified about")
    summary: str = Field(..., description="Notification summary")
    status: str = Field(default="sent", description="sent/read/archived")
    notification_timestamp: datetime = Field(..., description="When notification was sent")
    created_at: Optional[datetime] = None


class NotificationDetail(BaseModel):
    """Notification detail for UI display with all required fields."""
    notification_id: str = Field(..., description="Unique notification ID for reference")
    case_id: str = Field(..., description="Case ID for tracking")
    timestamp: datetime = Field(..., description="ISO timestamp when notification was sent")
    summary: str = Field(..., description="Human-readable notification summary")
    action_type: str = Field(..., description="Type of action")
    status: str = Field(default="sent", description="sent/read/archived")
    priority: Optional[str] = Field(None, description="critical/high/medium/low")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional details")


class CaseWorkflow(BaseModel):
    """Complete case workflow definition."""
    case_id: str
    application_id: str
    action_type: str
    workflow_steps: List[WorkflowStep]
    current_step: int = Field(default=1, description="Current step number")
    status: str = Field(default="pending", description="pending/in_progress/completed")
    created_at: Optional[datetime] = None


class CaseStatus(BaseModel):
    """Current status of a compliance case."""
    case_id: str
    application_id: str
    status: str = Field(..., description="Current status")
    action_type: str
    priority: str
    current_workflow_step: int
    total_workflow_steps: int
    workflow_progress_percentage: float
    last_updated: datetime
    next_action: Optional[str] = None
    completion_estimate: Optional[str] = None


class ActionAuditEntry(BaseModel):
    """Audit trail entry for action."""
    case_id: str
    action_type: str
    previous_status: Optional[str] = None
    new_status: str
    actor: str = Field(..., description="User or system that made change")
    notes: Optional[str] = None
    audit_timestamp: datetime


class ComplianceAnalysis(BaseModel):
    """Complete compliance analysis result."""
    application_id: str
    classification: str
    action_suggestion: ActionSuggestion
    compliance_ready: bool
    timestamp: Optional[datetime] = None


class ActionExecutionResult(BaseModel):
    """Result of executing an action."""
    case_id: str
    action_type: str
    success: bool
    message: str
    executed_at: datetime
    next_step: Optional[str] = None
    errors: List[str] = Field(default_factory=list)


class CaseNotificationSummary(BaseModel):
    """Summary of case with latest notification."""
    case_id: str
    application_id: str
    status: str
    action_type: str
    latest_notification: Optional[NotificationDetail] = None
    notification_count: int = Field(default=0, description="Total notifications for case")
    workflow_progress: float = Field(..., ge=0, le=100, description="Percentage complete")


class ComplianceRules(BaseModel):
    """Compliance rules configuration."""
    effective_date: datetime
    min_credit_auto_disburse: int = Field(default=700)
    max_dti_auto_disburse: float = Field(default=45)
    min_confidence_disburse: float = Field(default=80)
    max_dti_request_collateral: float = Field(default=50)
    min_credit_income_verification: int = Field(default=650)
    max_risk_score_review: float = Field(default=60)
    max_loan_to_income_high: float = Field(default=8.0)
    anomaly_escalation_threshold: int = Field(default=2, description="Number of high anomalies to escalate")
