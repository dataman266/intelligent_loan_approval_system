from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class ApplicationCreate(BaseModel):
    """Schema for creating a new loan application"""
    applicant_id: str = Field(..., min_length=3, description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Applicant age")
    income: float = Field(..., gt=0, description="Annual income")
    employment_type: str = Field(..., min_length=1, description="Type of employment")
    credit_score: int = Field(..., ge=300, le=850, description="Credit score")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount")
    tenure_months: int = Field(..., ge=6, le=360, description="Loan tenure in months")
    existing_liabilities: float = Field(..., ge=0, description="Existing liabilities")
    location: str = Field(..., min_length=1, description="Location (city/state)")
    status: Optional[str] = Field("pending", description="Application status")
    approval_probability: Optional[float] = Field(None, ge=0, le=1)
    approval_reason: Optional[str] = Field(None, max_length=500)

    class Config:
        json_schema_extra = {
            "example": {
                "applicant_id": "APPL-001",
                "age": 35,
                "income": 75000,
                "employment_type": "Salaried",
                "credit_score": 750,
                "loan_amount": 300000,
                "tenure_months": 60,
                "existing_liabilities": 50000,
                "location": "San Francisco, CA"
            }
        }


class ApplicationUpdate(BaseModel):
    """Schema for updating an application"""
    status: Optional[str] = Field(None, description="New status (pending/approved/rejected)")
    approval_probability: Optional[float] = Field(None, ge=0, le=1)
    approval_reason: Optional[str] = Field(None, max_length=500)


class CreditSummary(BaseModel):
    """Credit history summary"""
    category: str
    description: str
    risk: float


class IncomeStability(BaseModel):
    """Income stability metrics"""
    score: float = Field(..., ge=0, le=100)
    description: str


class EmploymentRisk(BaseModel):
    """Employment risk metrics"""
    level: str
    score: float


class ApplicationMetrics(BaseModel):
    """Loan application metrics"""
    income_stability: IncomeStability
    employment_risk: EmploymentRisk
    credit_summary: CreditSummary
    completeness_percentage: float
    weighted_approval_score: Optional[float] = None


class ApplicationResponse(BaseModel):
    """Response for application retrieval/creation"""
    application_id: str
    application_number: str
    applicant_id: str
    age: int
    income: float
    employment_type: str
    credit_score: int
    loan_amount: float
    tenure_months: int
    existing_liabilities: float
    location: str
    status: str
    approval_probability: Optional[float] = None
    approval_reason: Optional[str] = None
    application_timestamp: str
    metrics: ApplicationMetrics


class ApplicationDetail(BaseModel):
    """Detailed application with all fields"""
    id: int
    application_id: str
    application_number: str
    applicant_id: str
    age: int
    income: float
    employment_type: str
    credit_score: int
    loan_amount: float
    tenure_months: int
    existing_liabilities: float
    location: str
    status: str
    approval_probability: Optional[float] = None
    approval_reason: Optional[str] = None
    application_timestamp: str
    created_at: str
    updated_timestamp: Optional[str] = None
    is_deleted: bool = False


class ValidationError(BaseModel):
    """Validation error detail"""
    field: str
    message: str


class ValidationResult(BaseModel):
    """Result of validation"""
    is_valid: bool
    errors: Dict[str, str]
    warnings: List[str]
    completeness_percentage: float
    missing_fields: List[str] = []
    invalid_fields: List[str] = []


class AssessmentResult(BaseModel):
    """Detailed assessment of loan application"""
    income_stability_score: float
    income_stability_description: str
    employment_risk_level: str
    employment_risk_score: float
    credit_summary: CreditSummary
    application_completeness: Dict[str, Any]
    weighted_approval_score: float
    decision: str  # approved, rejected, pending
    debt_to_income_ratio: float


class PaginatedResponse(BaseModel):
    """Paginated list response"""
    success: bool = True
    data: List[ApplicationDetail]
    total_count: int
    returned_count: int
    limit: int
    offset: int


class DeleteResponse(BaseModel):
    """Response for deletion"""
    success: bool
    message: str
    application_id: str


class ErrorResponse(BaseModel):
    """Error response"""
    success: bool = False
    error: str
    detail: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
