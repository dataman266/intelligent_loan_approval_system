"""Financial risk analysis calculations and assessments"""


def calculate_debt_to_income_ratio(income: float, liabilities: float,
                                   loan_amount: float, tenure_months: int) -> float:
    """Calculate Debt-to-Income (DTI) ratio as percentage"""
    if income <= 0:
        return 100.0

    monthly_income = income / 12
    monthly_loan_payment = loan_amount / tenure_months
    total_monthly_debt = liabilities / 12 + monthly_loan_payment

    dti_ratio = (total_monthly_debt / monthly_income) * 100
    return min(100.0, dti_ratio)


def categorize_dti_risk(dti_ratio: float) -> tuple:
    """Categorize DTI ratio into risk level"""
    if dti_ratio < 36:
        return ("Low", 0.2, "DTI ratio is within acceptable range (<36%)")
    elif dti_ratio < 50:
        return ("Medium", 0.5, "DTI ratio is moderate (36-50%)")
    elif dti_ratio < 70:
        return ("High", 0.8, "DTI ratio is elevated (50-70%)")
    else:
        return ("Very High", 0.95, "DTI ratio is critical (>70%)")


def assess_credit_risk_level(credit_score: int) -> tuple:
    """Assess credit score risk level"""
    if credit_score >= 750:
        return ("Excellent", 0.1, "Strong payment history with minimal risk")
    elif credit_score >= 700:
        return ("Good", 0.3, "Reliable credit behavior with low risk")
    elif credit_score >= 650:
        return ("Fair", 0.5, "Moderate credit concerns")
    elif credit_score >= 600:
        return ("Poor", 0.7, "Significant credit issues")
    else:
        return ("Very Poor", 0.95, "Critical credit concerns")


def calculate_loan_amount_risk(loan_amount: float, income: float,
                              credit_score: int, age: int,
                              employment_type: str) -> dict:
    """Calculate risk factors related to loan amount"""
    loan_to_income_ratio = loan_amount / max(income, 1)

    # Base risk
    if loan_to_income_ratio < 3:
        base_risk = 0.2
        ratio_desc = "Conservative (< 3x income)"
    elif loan_to_income_ratio < 5:
        base_risk = 0.5
        ratio_desc = "Moderate (3-5x income)"
    elif loan_to_income_ratio < 8:
        base_risk = 0.75
        ratio_desc = "Elevated (5-8x income)"
    else:
        base_risk = 0.95
        ratio_desc = "Aggressive (> 8x income)"

    # Adjust by credit score
    credit_multiplier = 1.0
    if credit_score < 600:
        credit_multiplier = 1.5
    elif credit_score < 650:
        credit_multiplier = 1.3

    # Adjust by age
    age_multiplier = 1.0
    if age < 25 or age > 65:
        age_multiplier = 1.2

    # Adjust by employment
    employment_multiplier = 1.0
    if employment_type.lower() in ["self-employed", "student", "unemployed"]:
        employment_multiplier = 1.3

    final_risk = min(1.0, base_risk * credit_multiplier * age_multiplier * employment_multiplier)

    if final_risk < 0.35:
        risk_level = "Low"
    elif final_risk < 0.65:
        risk_level = "Medium"
    elif final_risk < 0.85:
        risk_level = "High"
    else:
        risk_level = "Very High"

    return {
        "risk_level": risk_level,
        "risk_score": final_risk,
        "loan_to_income_ratio": loan_to_income_ratio,
        "ratio_description": ratio_desc,
        "factors": {
            "credit_adjustment": credit_multiplier,
            "age_adjustment": age_multiplier,
            "employment_adjustment": employment_multiplier
        }
    }


def detect_anomalies(application_data: dict, baselines: dict = None) -> list:
    """Detect anomalies in loan application data"""
    anomalies = []

    age = application_data.get("age", 0)
    income = application_data.get("income", 0)
    credit_score = application_data.get("credit_score", 600)
    loan_amount = application_data.get("loan_amount", 0)
    tenure_months = application_data.get("tenure_months", 60)
    employment_type = application_data.get("employment_type", "").lower()

    # Age anomalies
    if age < 18:
        anomalies.append({
            "type": "age_too_young",
            "severity": "critical",
            "message": f"Applicant age ({age}) is below legal minimum"
        })
    elif age > 75:
        anomalies.append({
            "type": "age_too_old",
            "severity": "high",
            "message": f"Applicant age ({age}) may indicate retirement concerns"
        })
    elif age < 22:
        anomalies.append({
            "type": "age_young",
            "severity": "medium",
            "message": f"Applicant age ({age}) indicates limited credit history"
        })

    # Income anomalies
    if income < 15000:
        anomalies.append({
            "type": "income_very_low",
            "severity": "high",
            "message": f"Annual income (${income}) is extremely low"
        })
    elif income > 500000:
        anomalies.append({
            "type": "income_extremely_high",
            "severity": "medium",
            "message": f"Annual income (${income}) is unusually high - verify authenticity"
        })

    # Credit score anomalies
    if credit_score < 550:
        anomalies.append({
            "type": "credit_critical",
            "severity": "critical",
            "message": f"Credit score ({credit_score}) indicates severe credit issues"
        })

    # Loan amount anomalies
    loan_to_income = loan_amount / max(income, 1)
    if loan_to_income > 10:
        anomalies.append({
            "type": "loan_extremely_high",
            "severity": "high",
            "message": f"Loan amount ({loan_to_income:.1f}x income) is unusually aggressive"
        })

    # DTI anomalies (before payment)
    dti = calculate_debt_to_income_ratio(income,
                                         application_data.get("existing_liabilities", 0),
                                         loan_amount, tenure_months)
    if dti > 70:
        anomalies.append({
            "type": "dti_critical",
            "severity": "critical",
            "message": f"Debt-to-income ratio ({dti:.1f}%) is critically high"
        })

    # Employment anomalies
    if employment_type == "student" and age > 30:
        anomalies.append({
            "type": "student_age_mismatch",
            "severity": "medium",
            "message": "Applicant listed as student but age suggests employment"
        })

    # Tenure anomalies
    if tenure_months < 6:
        anomalies.append({
            "type": "tenure_very_short",
            "severity": "low",
            "message": "Loan tenure is unusually short"
        })
    elif tenure_months > 360:
        anomalies.append({
            "type": "tenure_very_long",
            "severity": "medium",
            "message": "Loan tenure (>30 years) is unusually long"
        })

    return anomalies


def calculate_risk_score(dti_risk: float, credit_risk: float,
                        loan_risk: float, anomalies: list) -> float:
    """Calculate overall risk score (0-100)"""
    base_score = (dti_risk * 0.3 + credit_risk * 0.35 + loan_risk * 0.35) * 100

    anomaly_penalty = 0
    for anomaly in anomalies:
        if anomaly["severity"] == "critical":
            anomaly_penalty += 20
        elif anomaly["severity"] == "high":
            anomaly_penalty += 10
        elif anomaly["severity"] == "medium":
            anomaly_penalty += 5
        elif anomaly["severity"] == "low":
            anomaly_penalty += 2

    final_score = min(100.0, base_score + anomaly_penalty)
    return final_score


def categorize_overall_risk(risk_score: float) -> str:
    """Categorize overall risk level"""
    if risk_score < 25:
        return "Low"
    elif risk_score < 50:
        return "Medium"
    elif risk_score < 75:
        return "High"
    else:
        return "Very High"


def generate_risk_reasoning(analysis_results: dict) -> str:
    """Generate human-readable reasoning for risk assessment"""
    reasoning_parts = []

    # DTI analysis
    dti_ratio = analysis_results.get("dti_ratio", 0)
    dti_risk_level = analysis_results.get("dti_risk_level", "Unknown")
    reasoning_parts.append(
        f"Debt-to-Income (DTI) ratio of {dti_ratio:.1f}% is {dti_risk_level.lower()}. "
    )

    # Credit analysis
    credit_risk = analysis_results.get("credit_risk_level", "Unknown")
    credit_score = analysis_results.get("credit_score", 0)
    reasoning_parts.append(
        f"Credit score of {credit_score} indicates {credit_risk.lower()} credit profile. "
    )

    # Loan amount analysis
    loan_risk = analysis_results.get("loan_amount_risk_level", "Unknown")
    reasoning_parts.append(
        f"Loan amount relative to income poses {loan_risk.lower()} risk. "
    )

    # Anomalies
    anomalies = analysis_results.get("anomalies_detected", [])
    if anomalies:
        critical_anomalies = [a for a in anomalies if a["severity"] == "critical"]
        high_anomalies = [a for a in anomalies if a["severity"] == "high"]

        if critical_anomalies:
            reasoning_parts.append(
                f"CRITICAL: {len(critical_anomalies)} significant issues detected: "
                f"{', '.join([a['message'] for a in critical_anomalies])}. "
            )
        elif high_anomalies:
            reasoning_parts.append(
                f"Several concerning factors identified: "
                f"{', '.join([a['message'] for a in high_anomalies[:2]])}. "
            )
    else:
        reasoning_parts.append("No significant anomalies detected. ")

    # Overall assessment
    risk_score = analysis_results.get("risk_score", 0)
    risk_level = analysis_results.get("overall_risk_level", "Unknown")

    if risk_level == "Low":
        reasoning_parts.append(
            f"Overall assessment: Strong applicant with low risk profile (score: {risk_score:.0f})."
        )
    elif risk_level == "Medium":
        reasoning_parts.append(
            f"Overall assessment: Acceptable applicant with moderate risk (score: {risk_score:.0f}). "
            "Recommend standard verification procedures."
        )
    elif risk_level == "High":
        reasoning_parts.append(
            f"Overall assessment: High-risk applicant (score: {risk_score:.0f}). "
            "Recommend enhanced verification and higher interest rate consideration."
        )
    else:
        reasoning_parts.append(
            f"Overall assessment: Very high-risk applicant (score: {risk_score:.0f}). "
            "Recommend rejection or significant risk mitigation measures."
        )

    return " ".join(reasoning_parts)


def perform_complete_risk_analysis(application_data: dict,
                                   baselines: dict = None) -> dict:
    """Perform complete risk analysis on application"""
    # Calculate DTI
    dti_ratio = calculate_debt_to_income_ratio(
        application_data.get("income", 0),
        application_data.get("existing_liabilities", 0),
        application_data.get("loan_amount", 0),
        application_data.get("tenure_months", 60)
    )
    dti_risk_level, dti_risk_score, dti_desc = categorize_dti_risk(dti_ratio)

    # Assess credit risk
    credit_score = application_data.get("credit_score", 600)
    credit_risk_level, credit_risk_score, credit_desc = assess_credit_risk_level(credit_score)

    # Analyze loan amount risk
    loan_risk_analysis = calculate_loan_amount_risk(
        application_data.get("loan_amount", 0),
        application_data.get("income", 0),
        credit_score,
        application_data.get("age", 30),
        application_data.get("employment_type", "")
    )
    loan_amount_risk_level = loan_risk_analysis["risk_level"]
    loan_risk_score = loan_risk_analysis["risk_score"]

    # Detect anomalies
    anomalies = detect_anomalies(application_data, baselines)

    # Calculate risk score
    risk_score = calculate_risk_score(dti_risk_score, credit_risk_score,
                                      loan_risk_score, anomalies)

    # Categorize overall risk
    overall_risk_level = categorize_overall_risk(risk_score)

    # Generate reasoning
    analysis_for_reasoning = {
        "dti_ratio": dti_ratio,
        "dti_risk_level": dti_risk_level,
        "credit_risk_level": credit_risk_level,
        "credit_score": credit_score,
        "loan_amount_risk_level": loan_amount_risk_level,
        "anomalies_detected": anomalies,
        "risk_score": risk_score,
        "overall_risk_level": overall_risk_level
    }
    reasoning = generate_risk_reasoning(analysis_for_reasoning)

    # Compile complete result
    result = {
        "application_id": application_data.get("application_id"),
        "dti_ratio": dti_ratio,
        "dti_risk_level": dti_risk_level,
        "credit_risk_level": credit_risk_level,
        "loan_amount_risk_level": loan_amount_risk_level,
        "anomalies_detected": anomalies,
        "risk_score": risk_score,
        "overall_risk_level": overall_risk_level,
        "reasoning": reasoning,
        "analysis_timestamp": None  # Will be set by MCP server
    }

    return result
