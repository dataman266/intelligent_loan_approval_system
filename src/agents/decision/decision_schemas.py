"""
Pydantic schemas for Loan Decision Agent

Type-safe validation models for decision data structures.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


class DecisionFactor(BaseModel):
    """Individual decision factor with importance weighting."""
    rank: int = Field(..., description="Factor rank (1-5)")
    type: str = Field(..., description="Factor type (e.g., credit_profile, dti_analysis)")
    description: str = Field(..., description="Human-readable description")
    value: Any = Field(..., description="Factor value")
    impact: str = Field(..., description="Positive/Negative/Neutral")
    weight: float = Field(..., description="Importance weight (0-1)")


class DecisionMetrics(BaseModel):
    """Core decision metrics."""
    approval_score: float = Field(..., ge=0.0, le=1.0, description="Composite approval score (0-1)")
    risk_score: float = Field(..., ge=0.0, le=100.0, description="Risk score (0-100)")
    confidence_level: float = Field(..., ge=0.0, le=100.0, description="Confidence percentage")
    dti_risk_score: float = Field(..., ge=0.0, le=1.0)
    credit_risk_score: float = Field(..., ge=0.0, le=1.0)
    loan_risk_score: float = Field(..., ge=0.0, le=1.0)
    income_stability: float = Field(..., ge=0.0, le=1.0)


class DecisionRationale(BaseModel):
    """Detailed reasoning behind decision."""
    dti_risk: float
    credit_risk: float
    loan_risk: float
    income_stability: float
    anomaly_count: int = Field(..., ge=0)
    critical_anomalies: int = Field(..., ge=0)
    completeness_percentage: float = Field(..., ge=0.0, le=100.0)


class LoanDecisionResult(BaseModel):
    """Complete loan decision output."""
    application_id: str
    classification: str = Field(..., description="Approve/Reject/Review")
    classification_reason: str
    approval_score: float = Field(..., ge=0.0, le=1.0)
    risk_score: float = Field(..., ge=0.0, le=100.0)
    confidence_level: float = Field(..., ge=0.0, le=100.0)
    key_factors: List[DecisionFactor] = Field(..., max_items=5)
    explanation: str = Field(..., description="Natural language explanation")
    decision_rationale: DecisionRationale


class DecisionThreshold(BaseModel):
    """Decision threshold configuration."""
    approve_threshold: float = Field(default=0.40, ge=0.0, le=1.0)
    reject_threshold: float = Field(default=0.65, ge=0.0, le=1.0)
    min_confidence_approve: float = Field(default=75.0, ge=0.0, le=100.0)
    min_confidence_reject: float = Field(default=60.0, ge=0.0, le=100.0)
    review_range_min: float = Field(default=0.40, ge=0.0, le=1.0)
    review_range_max: float = Field(default=0.65, ge=0.0, le=1.0)


class PolicyRule(BaseModel):
    """Individual policy rule."""
    policy_id: str
    name: str
    description: str
    rule_type: str = Field(..., description="approval_bonus, approval_penalty, etc.")
    condition: str
    impact: float = Field(..., description="Impact on score or threshold")
    priority: int = Field(default=0, ge=0)


class PolicyRules(BaseModel):
    """Loan policy rules configuration."""
    effective_date: datetime
    rules: List[PolicyRule]
    dti_limits: Dict[str, float] = Field(
        default={"low_max": 0.36, "medium_max": 0.50, "high_max": 0.70},
        description="DTI ratio limits"
    )
    credit_score_thresholds: Dict[str, int] = Field(
        default={
            "excellent": 750,
            "good": 700,
            "fair": 650,
            "poor": 600,
            "very_poor": 0
        },
        description="Credit score category thresholds"
    )
    loan_to_income_limits: Dict[str, float] = Field(
        default={"low_max": 3.0, "medium_max": 5.0, "high_max": 8.0},
        description="Loan-to-income ratio limits"
    )


class LoanDecisionRecord(BaseModel):
    """Database record for stored decision."""
    id: Optional[int] = None
    application_id: str = Field(..., unique=True)
    classification: str = Field(..., description="Approve/Reject/Review")
    risk_score: float
    confidence_level: float
    key_factors: List[Dict[str, Any]]
    explanation: str
    decision_rationale: Dict[str, Any]
    approval_score: Optional[float] = None
    decision_timestamp: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_timestamp: Optional[datetime] = None

    class Config:
        extra = "allow"


class HistoricalDecisionQuery(BaseModel):
    """Query parameters for historical decision analysis."""
    classification: Optional[str] = Field(None, description="Filter by Approve/Reject/Review")
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    min_confidence: Optional[float] = Field(None, ge=0.0, le=100.0)
    max_confidence: Optional[float] = Field(None, ge=0.0, le=100.0)
    min_risk_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    max_risk_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class DecisionStatistics(BaseModel):
    """Decision statistics from historical data."""
    total_decisions: int
    approval_rate: float = Field(..., ge=0.0, le=1.0)
    rejection_rate: float = Field(..., ge=0.0, le=1.0)
    review_rate: float = Field(..., ge=0.0, le=1.0)
    avg_confidence: float
    avg_risk_score: float
    avg_approval_score: float
    confidence_distribution: Dict[str, int]


class AuditTrailEntry(BaseModel):
    """Single audit trail entry."""
    timestamp: datetime
    action: str = Field(..., description="Decision made, decision updated, decision reviewed, etc.")
    actor: str = Field(..., description="User or system that performed action")
    change_details: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class DecisionAuditTrail(BaseModel):
    """Complete audit trail for a decision."""
    application_id: str
    created_by: str
    created_at: datetime
    entries: List[AuditTrailEntry]
    current_decision: LoanDecisionRecord
    revision_count: int
