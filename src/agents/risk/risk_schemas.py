from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class Anomaly(BaseModel):
    """Detected anomaly in application"""
    type: str = Field(..., description="Type of anomaly (e.g., age_too_young)")
    severity: str = Field(..., description="Severity level (critical/high/medium/low)")
    message: str = Field(..., description="Description of anomaly")


class DTIAnalysis(BaseModel):
    """Debt-to-Income ratio analysis"""
    dti_ratio: float = Field(..., ge=0, le=100, description="DTI ratio as percentage")
    dti_risk_level: str = Field(..., description="Risk level (Low/Medium/High/Very High)")
    dti_risk_score: float = Field(..., ge=0, le=1, description="Risk score (0-1)")
    description: str = Field(..., description="DTI analysis description")


class CreditRiskAssessment(BaseModel):
    """Credit score risk assessment"""
    credit_score: int = Field(..., ge=300, le=850, description="Applicant credit score")
    credit_risk_level: str = Field(..., description="Risk level (Excellent/Good/Fair/Poor/Very Poor)")
    credit_risk_score: float = Field(..., ge=0, le=1, description="Risk score (0-1)")
    description: str = Field(..., description="Credit risk description")


class LoanRiskAnalysis(BaseModel):
    """Loan amount risk analysis"""
    loan_amount_risk_level: str = Field(..., description="Risk level (Low/Medium/High/Very High)")
    loan_risk_score: float = Field(..., ge=0, le=1, description="Risk score (0-1)")
    loan_to_income_ratio: float = Field(..., description="Loan amount / annual income ratio")
    ratio_description: str = Field(..., description="Loan-to-income ratio description")
    factors: Dict[str, float] = Field(..., description="Risk adjustment factors")


class AnomalyDetection(BaseModel):
    """Anomaly detection results"""
    anomalies_detected: List[Anomaly] = Field(..., description="List of detected anomalies")
    critical_count: int = Field(default=0, description="Number of critical anomalies")
    high_count: int = Field(default=0, description="Number of high severity anomalies")
    medium_count: int = Field(default=0, description="Number of medium severity anomalies")


class RiskAnalysisResult(BaseModel):
    """Complete financial risk analysis result"""
    application_id: str = Field(..., description="Application ID")
    dti_ratio: float = Field(..., ge=0, le=100, description="Debt-to-income ratio percentage")
    dti_risk_level: str = Field(..., description="DTI risk level")
    credit_risk_level: str = Field(..., description="Credit risk level")
    loan_amount_risk_level: str = Field(..., description="Loan amount risk level")
    anomalies_detected: List[Anomaly] = Field(..., description="Detected anomalies")
    risk_score: float = Field(..., ge=0, le=100, description="Overall risk score (0-100)")
    overall_risk_level: str = Field(..., description="Overall risk level (Low/Medium/High/Very High)")
    reasoning: str = Field(..., description="Detailed reasoning for risk assessment")
    analysis_timestamp: Optional[str] = Field(None, description="When analysis was performed")


class RiskThresholds(BaseModel):
    """Risk assessment thresholds"""
    dti_thresholds: Dict[str, float] = Field(
        default={
            "low_max": 36,
            "medium_max": 50,
            "high_max": 70
        },
        description="DTI percentage thresholds"
    )
    credit_score_thresholds: Dict[str, int] = Field(
        default={
            "excellent": 750,
            "good": 700,
            "fair": 650,
            "poor": 600
        },
        description="Credit score thresholds"
    )
    loan_to_income_thresholds: Dict[str, float] = Field(
        default={
            "low": 3.0,
            "medium": 5.0,
            "high": 8.0
        },
        description="Loan-to-income ratio thresholds"
    )


class RiskAssessmentRecord(BaseModel):
    """Stored risk assessment record"""
    id: Optional[int] = None
    application_id: str
    dti_ratio: float
    dti_risk_level: str
    credit_risk_level: str
    loan_amount_risk_level: str
    anomalies_detected: List[Dict[str, Any]]
    risk_score: float
    overall_risk_level: str
    reasoning: str
    assessment_timestamp: Optional[str] = None
    created_at: Optional[str] = None
    updated_timestamp: Optional[str] = None


class StoreRiskAssessmentRequest(BaseModel):
    """Request to store risk assessment"""
    application_id: str = Field(..., description="Application ID")
    dti_ratio: float = Field(..., ge=0, le=100)
    dti_risk_level: str
    credit_risk_level: str
    loan_amount_risk_level: str
    anomalies_detected: List[Dict[str, Any]]
    risk_score: float = Field(..., ge=0, le=100)
    overall_risk_level: str
    reasoning: str


class RiskHistoryQuery(BaseModel):
    """Query parameters for historical risk data"""
    status: Optional[str] = Field(None, description="Filter by status (approved/rejected/pending)")
    employment_type: Optional[str] = Field(None, description="Filter by employment type")
    risk_level: Optional[str] = Field(None, description="Filter by risk level")
    limit: int = Field(default=100, ge=1, le=1000, description="Number of records")
    offset: int = Field(default=0, ge=0, description="Offset for pagination")
