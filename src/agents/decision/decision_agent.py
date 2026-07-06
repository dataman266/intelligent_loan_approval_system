"""
Loan Decision Agent

Orchestrates the decision-making process by synthesizing all assessment data
(application info, risk analysis) into final loan decisions with explanations.
"""

from typing import Dict, Any, Optional
from src.agents.decision.decision_calculations import (
    calculate_approval_score,
    calculate_confidence_score,
    extract_key_factors,
    classify_decision,
    generate_decision_narrative,
    perform_loan_decision_analysis
)
from src.agents.decision.decision_schemas import (
    LoanDecisionResult,
    DecisionRationale,
    DecisionMetrics
)


def synthesize_decision(
    application_data: Dict[str, Any],
    risk_analysis: Dict[str, Any],
    policies: Optional[Dict[str, Any]] = None
) -> LoanDecisionResult:
    """
    Main entry point: synthesize all assessment data into final decision.

    Args:
        application_data: Complete loan application data
        risk_analysis: Risk analysis results
        policies: Optional policy overrides

    Returns:
        LoanDecisionResult with all 5 decision components
    """
    # Run complete analysis
    analysis = perform_loan_decision_analysis(application_data, risk_analysis, policies)

    # Build decision rationale
    rationale = DecisionRationale(**analysis["decision_rationale"])

    # Create result object
    result = LoanDecisionResult(
        application_id=analysis["application_id"],
        classification=analysis["classification"],
        classification_reason=analysis["classification_reason"],
        approval_score=analysis["approval_score"],
        risk_score=analysis["risk_score"],
        confidence_level=analysis["confidence_level"],
        key_factors=analysis["key_factors"],
        explanation=analysis["explanation"],
        decision_rationale=rationale
    )

    return result


def classify_loan(
    metrics: Dict[str, Any],
    policies: Optional[Dict[str, Any]] = None
) -> tuple:
    """
    Classify loan as Approve/Reject/Review.

    Args:
        metrics: Decision metrics (approval_score, confidence_level, etc.)
        policies: Optional policy overrides

    Returns:
        Tuple of (classification, reason)
    """
    approval_score = metrics.get("approval_score", 0.5)
    confidence_level = metrics.get("confidence_level", 50)

    return classify_decision(approval_score, confidence_level, policies)


def calculate_confidence_level(
    metrics: Dict[str, Any],
    decision: str
) -> float:
    """
    Calculate confidence level for given decision.

    Args:
        metrics: Analysis metrics
        decision: Approve/Reject/Review decision

    Returns:
        Confidence level (0-100)
    """
    approval_score = metrics.get("approval_score", 0.5)
    anomalies = metrics.get("anomalies_detected", [])
    completeness = metrics.get("completeness_percentage", 0)
    income_stability = metrics.get("income_stability", 0.5)
    credit_risk = metrics.get("credit_risk", 0.5)

    confidence = calculate_confidence_score(
        approval_score, anomalies, completeness,
        income_stability, credit_risk
    )

    # Adjust confidence based on decision
    if decision == "Approve" and confidence < 75:
        confidence = min(confidence + 10, 85)
    elif decision == "Reject" and confidence < 60:
        confidence = min(confidence + 10, 70)

    return confidence


def identify_key_factors(
    application_data: Dict[str, Any],
    risk_analysis: Dict[str, Any]
) -> list:
    """
    Extract and rank top 3-5 decision factors.

    Args:
        application_data: Loan application data
        risk_analysis: Risk analysis results

    Returns:
        List of top decision factors ranked by importance
    """
    return extract_key_factors(application_data, risk_analysis)


def generate_decision_explanation(
    decision_data: Dict[str, Any]
) -> str:
    """
    Generate natural language explanation of decision.

    Args:
        decision_data: Complete decision analysis data

    Returns:
        Natural language explanation narrative
    """
    classification = decision_data.get("classification", "Review")
    key_factors = decision_data.get("key_factors", [])
    approval_score = decision_data.get("approval_score", 0)
    risk_analysis = decision_data.get("risk_analysis", {})
    application_data = decision_data.get("application_data", {})

    return generate_decision_narrative(
        classification, key_factors, approval_score,
        risk_analysis, application_data
    )


def perform_complete_decision(
    application_data: Dict[str, Any],
    risk_analysis: Dict[str, Any],
    policies: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Master orchestration function: execute complete decision process.

    Performs:
    1. Synthesis of all metrics into approval score
    2. Classification (Approve/Reject/Review)
    3. Confidence level calculation
    4. Key factor extraction
    5. Explanation generation

    Args:
        application_data: Complete loan application
        risk_analysis: Risk analysis results
        policies: Optional policy configurations

    Returns:
        Complete decision result with all components
    """
    # Execute analysis
    analysis = perform_loan_decision_analysis(application_data, risk_analysis, policies)

    # Convert to serializable dict
    result = {
        "application_id": analysis["application_id"],
        "classification": analysis["classification"],
        "classification_reason": analysis["classification_reason"],
        "approval_score": analysis["approval_score"],
        "risk_score": analysis["risk_score"],
        "confidence_level": analysis["confidence_level"],
        "key_factors": [
            {
                "rank": f.get("rank"),
                "type": f.get("type"),
                "description": f.get("description"),
                "value": f.get("value"),
                "impact": f.get("impact"),
                "weight": f.get("weight")
            }
            for f in analysis["key_factors"]
        ],
        "explanation": analysis["explanation"],
        "decision_rationale": analysis["decision_rationale"],
        "status": "decision_complete"
    }

    return result


def validate_decision_inputs(
    application_data: Dict[str, Any],
    risk_analysis: Dict[str, Any]
) -> tuple:
    """
    Validate that required data is present for decision-making.

    Args:
        application_data: Loan application data
        risk_analysis: Risk analysis results

    Returns:
        Tuple of (is_valid: bool, errors: list)
    """
    errors = []

    # Check application data
    required_app_fields = [
        "application_id", "age", "income", "employment_type",
        "credit_score", "loan_amount", "tenure_months"
    ]

    for field in required_app_fields:
        if field not in application_data or application_data[field] is None:
            errors.append(f"Missing application field: {field}")

    # Check risk analysis
    required_risk_fields = [
        "dti_ratio", "dti_risk_level", "credit_risk_level",
        "loan_amount_risk_level", "risk_score", "overall_risk_level",
        "anomalies_detected"
    ]

    for field in required_risk_fields:
        if field not in risk_analysis or risk_analysis[field] is None:
            errors.append(f"Missing risk analysis field: {field}")

    is_valid = len(errors) == 0
    return is_valid, errors


def get_decision_templates() -> Dict[str, str]:
    """
    Get standard decision templates for consistency.

    Returns:
        Dictionary of template strings for each classification
    """
    return {
        "approve": """
APPROVAL DECISION

Application ID: {application_id}
Approval Score: {approval_score:.1%}
Confidence: {confidence_level:.0f}%

Key Factors Supporting Approval:
{key_factors}

Risk Assessment:
- Overall Risk Level: {risk_level}
- Risk Score: {risk_score}/100
- DTI Ratio: {dti_ratio:.1f}%

Recommendation: APPROVE
This application meets approval criteria with strong underlying metrics.
""",
        "reject": """
REJECTION DECISION

Application ID: {application_id}
Approval Score: {approval_score:.1%}
Confidence: {confidence_level:.0f}%

Key Factors Supporting Rejection:
{key_factors}

Risk Assessment:
- Overall Risk Level: {risk_level}
- Risk Score: {risk_score}/100
- DTI Ratio: {dti_ratio:.1f}%

Recommendation: REJECT
This application carries significant risk factors requiring rejection.
""",
        "review": """
MANUAL REVIEW REQUIRED

Application ID: {application_id}
Approval Score: {approval_score:.1%}
Confidence: {confidence_level:.0f}%

Key Factors:
{key_factors}

Risk Assessment:
- Overall Risk Level: {risk_level}
- Risk Score: {risk_score}/100
- DTI Ratio: {dti_ratio:.1f}%

Recommendation: REVIEW
This application requires manual underwriting review due to mixed signals.
"""
    }


def format_decision_for_display(
    decision_result: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Format decision result for display/API response.

    Args:
        decision_result: Raw decision result

    Returns:
        Formatted decision with display-friendly values
    """
    return {
        "application_id": decision_result.get("application_id"),
        "classification": decision_result.get("classification"),
        "classification_reason": decision_result.get("classification_reason"),
        "approval_score": round(decision_result.get("approval_score", 0) * 100, 1),
        "approval_score_display": f"{decision_result.get('approval_score', 0) * 100:.0f}%",
        "risk_score": round(decision_result.get("risk_score", 0), 1),
        "confidence_level": round(decision_result.get("confidence_level", 0), 1),
        "confidence_level_display": f"{decision_result.get('confidence_level', 0):.0f}%",
        "key_factors": [
            {
                "rank": f.get("rank"),
                "type": f.get("type"),
                "description": f.get("description"),
                "impact": f.get("impact")
            }
            for f in decision_result.get("key_factors", [])
        ],
        "explanation": decision_result.get("explanation"),
        "rationale_summary": {
            "anomalies": decision_result.get("decision_rationale", {}).get("critical_anomalies", 0),
            "completeness": f"{decision_result.get('decision_rationale', {}).get('completeness_percentage', 0):.0f}%"
        }
    }
