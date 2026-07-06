"""
Loan Decision Calculation Functions

Core decision-making logic independent of frameworks.
Synthesizes application data and risk analysis into final lending decisions.
"""

from typing import Dict, List, Tuple, Any


def calculate_approval_score(
    dti_risk: float,
    credit_risk: float,
    loan_risk: float,
    income_stability: float
) -> float:
    """
    Calculate composite approval score from risk factors.

    Args:
        dti_risk: DTI risk score (0-1)
        credit_risk: Credit risk score (0-1)
        loan_risk: Loan amount risk score (0-1)
        income_stability: Income stability score (0-1)

    Returns:
        Approval score (0-1, where 0 is safest and 1 is riskiest)
    """
    # Weighted combination of risk factors
    approval_score = (
        dti_risk * 0.30 +
        credit_risk * 0.35 +
        loan_risk * 0.25 +
        (1.0 - income_stability) * 0.10
    )
    return min(1.0, max(0.0, approval_score))


def calculate_confidence_score(
    approval_score: float,
    anomalies: List[Dict[str, Any]],
    completeness_percentage: float,
    income_stability: float,
    credit_risk: float
) -> float:
    """
    Calculate decision confidence level (0-100).

    Args:
        approval_score: Calculated approval score (0-1)
        anomalies: List of detected anomalies with severity
        completeness_percentage: Application completeness (0-100)
        income_stability: Income stability score (0-1)
        credit_risk: Credit risk score (0-1)

    Returns:
        Confidence percentage (0-100)
    """
    base_confidence = 80.0

    # Application completeness bonus
    if completeness_percentage >= 100:
        base_confidence += 10
    elif completeness_percentage >= 80:
        base_confidence += 5

    # Anomaly penalties
    critical_count = sum(1 for a in anomalies if a.get("severity") == "critical")
    high_count = sum(1 for a in anomalies if a.get("severity") == "high")
    medium_count = sum(1 for a in anomalies if a.get("severity") == "medium")

    base_confidence -= (critical_count * 20)
    base_confidence -= (high_count * 10)
    base_confidence -= (medium_count * 5)

    # No anomalies bonus
    if len(anomalies) == 0:
        base_confidence += 10

    # Income stability adjustment
    if income_stability >= 0.7:
        base_confidence += 5
    else:
        base_confidence -= 10

    # Credit risk adjustment
    if credit_risk <= 0.2:
        base_confidence += 5
    elif credit_risk >= 0.7:
        base_confidence -= 15

    # Clamp to 0-100
    return max(0.0, min(100.0, base_confidence))


def extract_key_factors(
    application_data: Dict[str, Any],
    risk_analysis: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Extract and rank top decision factors from application and risk data.

    Args:
        application_data: Loan application details
        risk_analysis: Risk analysis results

    Returns:
        List of factors ranked by importance (top 3-5)
    """
    factors = []

    # Factor 1: Credit Profile
    credit_score = application_data.get("credit_score", 0)
    credit_risk = risk_analysis.get("credit_risk_level", "Fair")

    if credit_score >= 750:
        factors.append({
            "rank": 1,
            "type": "credit_profile",
            "description": "Excellent credit score",
            "value": credit_score,
            "impact": "Positive",
            "weight": 0.35
        })
    elif credit_score >= 700:
        factors.append({
            "rank": 1,
            "type": "credit_profile",
            "description": "Good credit score",
            "value": credit_score,
            "impact": "Positive",
            "weight": 0.30
        })
    elif credit_score >= 650:
        factors.append({
            "rank": 1,
            "type": "credit_profile",
            "description": "Fair credit profile with some concerns",
            "value": credit_score,
            "impact": "Neutral",
            "weight": 0.25
        })
    else:
        factors.append({
            "rank": 1,
            "type": "credit_profile",
            "description": "Poor credit score - significant risk",
            "value": credit_score,
            "impact": "Negative",
            "weight": 0.40
        })

    # Factor 2: Debt-to-Income Ratio
    dti_ratio = risk_analysis.get("dti_ratio", 0)
    dti_level = risk_analysis.get("dti_risk_level", "Medium")

    if dti_ratio < 36:
        impact = "Positive"
        weight = 0.25
        desc = f"Healthy DTI ratio ({dti_ratio:.1f}%)"
    elif dti_ratio < 50:
        impact = "Neutral"
        weight = 0.28
        desc = f"Moderate DTI ratio ({dti_ratio:.1f}%)"
    elif dti_ratio < 70:
        impact = "Negative"
        weight = 0.30
        desc = f"High DTI ratio ({dti_ratio:.1f}%)"
    else:
        impact = "Negative"
        weight = 0.35
        desc = f"Critical DTI ratio ({dti_ratio:.1f}%)"

    factors.append({
        "rank": 2,
        "type": "dti_analysis",
        "description": desc,
        "value": dti_ratio,
        "impact": impact,
        "weight": weight
    })

    # Factor 3: Loan Amount Assessment
    loan_amount = application_data.get("loan_amount", 0)
    income = application_data.get("income", 1)
    loan_to_income = loan_amount / income if income > 0 else 0

    if loan_to_income < 3:
        impact = "Positive"
        desc = f"Conservative loan amount ({loan_to_income:.1f}x income)"
    elif loan_to_income < 5:
        impact = "Neutral"
        desc = f"Reasonable loan amount ({loan_to_income:.1f}x income)"
    elif loan_to_income < 8:
        impact = "Negative"
        desc = f"Large loan amount ({loan_to_income:.1f}x income)"
    else:
        impact = "Negative"
        desc = f"Aggressive loan amount ({loan_to_income:.1f}x income)"

    factors.append({
        "rank": 3,
        "type": "loan_amount",
        "description": desc,
        "value": loan_to_income,
        "impact": impact,
        "weight": 0.20
    })

    # Factor 4: Income Stability
    employment_type = application_data.get("employment_type", "Unknown")

    if employment_type == "Salaried":
        factors.append({
            "rank": 4,
            "type": "income_stability",
            "description": "Stable salaried employment",
            "value": employment_type,
            "impact": "Positive",
            "weight": 0.10
        })
    elif employment_type == "Self-Employed":
        factors.append({
            "rank": 4,
            "type": "income_stability",
            "description": "Self-employed - variable income",
            "value": employment_type,
            "impact": "Negative",
            "weight": 0.12
        })
    else:
        factors.append({
            "rank": 4,
            "type": "income_stability",
            "description": f"{employment_type} employment status",
            "value": employment_type,
            "impact": "Neutral",
            "weight": 0.10
        })

    # Factor 5: Anomalies
    anomalies = risk_analysis.get("anomalies_detected", [])
    if anomalies:
        critical = sum(1 for a in anomalies if a.get("severity") == "critical")
        high = sum(1 for a in anomalies if a.get("severity") == "high")

        if critical > 0:
            factors.append({
                "rank": 5,
                "type": "anomalies",
                "description": f"{critical} critical anomalies detected",
                "value": critical,
                "impact": "Negative",
                "weight": 0.20
            })
        elif high > 0:
            factors.append({
                "rank": 5,
                "type": "anomalies",
                "description": f"{high} significant anomalies detected",
                "value": high,
                "impact": "Negative",
                "weight": 0.15
            })
    else:
        factors.append({
            "rank": 5,
            "type": "anomalies",
            "description": "No anomalies detected",
            "value": 0,
            "impact": "Positive",
            "weight": 0.05
        })

    # Sort by rank and return top 5
    return sorted(factors, key=lambda x: x["rank"])[:5]


def classify_decision(
    approval_score: float,
    confidence_level: float,
    policies: Dict[str, Any] = None
) -> Tuple[str, str]:
    """
    Classify loan decision as Approve, Reject, or Review.

    Args:
        approval_score: Composite approval score (0-1)
        confidence_level: Decision confidence (0-100)
        policies: Optional policy overrides

    Returns:
        Tuple of (classification: str, reason: str)
    """
    if policies is None:
        policies = {
            "approve_threshold": 0.40,
            "reject_threshold": 0.65,
            "min_confidence_approve": 75,
            "min_confidence_reject": 60
        }

    approve_threshold = policies.get("approve_threshold", 0.40)
    reject_threshold = policies.get("reject_threshold", 0.65)
    min_conf_approve = policies.get("min_confidence_approve", 75)
    min_conf_reject = policies.get("min_confidence_reject", 60)

    # Approve decision
    if approval_score < approve_threshold and confidence_level > min_conf_approve:
        return "Approve", f"Low-risk profile with {confidence_level:.0f}% confidence"

    # Reject decision
    if approval_score >= reject_threshold and confidence_level > min_conf_reject:
        return "Reject", f"High-risk profile with {confidence_level:.0f}% confidence"

    # Review (default for middle ground or low confidence)
    reason = ""
    if 0.40 <= approval_score < 0.65:
        reason = "Approval score in medium-risk range"
    else:
        reason = "Confidence level below decision threshold"

    return "Review", f"Requires manual review. {reason}. Confidence: {confidence_level:.0f}%"


def generate_decision_narrative(
    classification: str,
    key_factors: List[Dict[str, Any]],
    approval_score: float,
    risk_analysis: Dict[str, Any],
    application_data: Dict[str, Any]
) -> str:
    """
    Generate plain English explanation of decision.

    Args:
        classification: Approve/Reject/Review
        key_factors: Top decision factors
        approval_score: Composite approval score
        risk_analysis: Risk analysis results
        application_data: Application details

    Returns:
        Natural language explanation
    """
    applicant_id = application_data.get("application_id", "Unknown")
    dti_ratio = risk_analysis.get("dti_ratio", 0)
    credit_score = application_data.get("credit_score", 0)
    loan_amount = application_data.get("loan_amount", 0)

    # Build factor summary
    factor_summaries = []
    for factor in key_factors[:3]:
        factor_summaries.append(
            f"• {factor['description']}"
        )

    factors_text = "\n".join(factor_summaries) if factor_summaries else "• No key factors"

    # Build risk summary
    anomalies = risk_analysis.get("anomalies_detected", [])
    anomaly_text = ""
    if anomalies:
        critical = sum(1 for a in anomalies if a.get("severity") == "critical")
        if critical > 0:
            anomaly_text = f"\n⚠️ ALERT: {critical} critical anomalies detected requiring attention."

    # Build recommendation
    if classification == "Approve":
        recommendation = "Application recommended for approval with standard loan terms."
    elif classification == "Reject":
        recommendation = "Application recommended for rejection due to high-risk profile."
    else:
        recommendation = "Application requires manual review by underwriting team."

    narrative = f"""
{classification.upper()} Decision on Application {applicant_id}:

Primary Factors:
{factors_text}

Risk Assessment:
• Debt-to-Income Ratio: {dti_ratio:.1f}% ({risk_analysis.get('dti_risk_level', 'Unknown')})
• Credit Score: {credit_score} ({risk_analysis.get('credit_risk_level', 'Unknown')})
• Loan Amount Risk: {risk_analysis.get('loan_amount_risk_level', 'Unknown')}

Approval Score: {approval_score * 100:.1f}/100{anomaly_text}

Recommendation: {recommendation}
"""
    return narrative.strip()


def perform_loan_decision_analysis(
    application_data: Dict[str, Any],
    risk_analysis: Dict[str, Any],
    policies: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Master function performing complete decision analysis.

    Args:
        application_data: Loan application data
        risk_analysis: Risk analysis results
        policies: Optional policy configurations

    Returns:
        Complete decision analysis result
    """
    # Extract risk factors
    dti_risk = {
        "Low": 0.2,
        "Medium": 0.5,
        "High": 0.8,
        "Very High": 0.95
    }.get(risk_analysis.get("dti_risk_level", "Medium"), 0.5)

    credit_risk = {
        "Excellent": 0.1,
        "Good": 0.3,
        "Fair": 0.5,
        "Poor": 0.7,
        "Very Poor": 0.95
    }.get(risk_analysis.get("credit_risk_level", "Fair"), 0.5)

    loan_risk = {
        "Low": 0.2,
        "Medium": 0.5,
        "High": 0.8,
        "Very High": 0.95
    }.get(risk_analysis.get("loan_amount_risk_level", "Medium"), 0.5)

    # Income stability (inverse of employment risk)
    employment_type = application_data.get("employment_type", "Unknown")
    income_stability = {
        "Salaried": 0.8,
        "Self-Employed": 0.5,
        "Student": 0.2,
        "Unemployed": 0.0
    }.get(employment_type, 0.5)

    # Calculate scores
    approval_score = calculate_approval_score(
        dti_risk, credit_risk, loan_risk, income_stability
    )

    anomalies = risk_analysis.get("anomalies_detected", [])
    completeness = application_data.get("completeness_percentage", 0)

    confidence_level = calculate_confidence_score(
        approval_score, anomalies, completeness,
        income_stability, credit_risk
    )

    # Extract key factors
    key_factors = extract_key_factors(application_data, risk_analysis)

    # Classify decision
    classification, classification_reason = classify_decision(
        approval_score, confidence_level, policies
    )

    # Generate explanation
    explanation = generate_decision_narrative(
        classification, key_factors, approval_score,
        risk_analysis, application_data
    )

    return {
        "application_id": application_data.get("application_id"),
        "classification": classification,
        "classification_reason": classification_reason,
        "approval_score": approval_score,
        "risk_score": risk_analysis.get("risk_score", 0),
        "confidence_level": confidence_level,
        "key_factors": key_factors,
        "explanation": explanation,
        "decision_rationale": {
            "dti_risk": dti_risk,
            "credit_risk": credit_risk,
            "loan_risk": loan_risk,
            "income_stability": income_stability,
            "anomaly_count": len(anomalies),
            "critical_anomalies": sum(1 for a in anomalies if a.get("severity") == "critical"),
            "completeness_percentage": completeness
        }
    }
