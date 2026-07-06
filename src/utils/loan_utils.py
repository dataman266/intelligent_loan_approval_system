"""Business logic and utility functions for loan processing"""


def calculate_income_stability_score(loan_data: dict) -> tuple:
    """Calculate income stability score (0-100)"""
    employment_type = loan_data.get("employment_type", "").lower()
    income = loan_data.get("income", 0)
    loan_amount = loan_data.get("loan_amount", 1)
    existing_liabilities = loan_data.get("existing_liabilities", 0)

    base_scores = {
        "employed": 75,
        "self-employed": 55,
        "student": 25,
        "unemployed": 5
    }
    base_score = base_scores.get(employment_type, 50)

    income_ratio = income / max(loan_amount, 1)
    if income_ratio < 0.5:
        adjustment = -15
    elif income_ratio < 1:
        adjustment = -10
    elif income_ratio < 2:
        adjustment = 0
    else:
        adjustment = 10

    if existing_liabilities > income * 0.5:
        adjustment -= 10

    stability_score = max(0, min(100, base_score + adjustment))

    description = {
        "employed": "Stable salaried income",
        "self-employed": "Variable self-employment income",
        "student": "Student with limited income",
        "unemployed": "Currently unemployed"
    }.get(employment_type, "Unknown employment type")

    return stability_score, description


def calculate_employment_risk(employment_type: str, age: int, income: float) -> tuple:
    """Calculate employment risk level and score"""
    employment_type = employment_type.lower()

    type_risk = {
        "employed": 0.2,
        "self-employed": 0.5,
        "student": 0.8,
        "unemployed": 0.9
    }
    base_risk = type_risk.get(employment_type, 0.5)

    if 25 <= age <= 55:
        age_adjustment = 0
    elif age < 25 or age > 55:
        age_adjustment = 0.1
    else:
        age_adjustment = 0

    risk_score = min(1.0, base_risk + age_adjustment)

    if risk_score < 0.35:
        risk_level = "Low"
    elif risk_score < 0.65:
        risk_level = "Medium"
    else:
        risk_level = "High"

    return risk_level, risk_score


def get_credit_history_summary(credit_score: int) -> dict:
    """Get credit history category and summary"""
    if credit_score >= 750:
        return {
            "category": "Excellent",
            "description": "Minimal credit risk - Strong payment history",
            "risk": 0.1
        }
    elif credit_score >= 700:
        return {
            "category": "Good",
            "description": "Low credit risk - Reliable borrower",
            "risk": 0.3
        }
    elif credit_score >= 650:
        return {
            "category": "Fair",
            "description": "Moderate credit risk - Some concerns",
            "risk": 0.5
        }
    elif credit_score >= 600:
        return {
            "category": "Poor",
            "description": "High credit risk - Payment issues",
            "risk": 0.7
        }
    else:
        return {
            "category": "Very Poor",
            "description": "Very high credit risk - Significant concerns",
            "risk": 0.9
        }


def check_application_completeness(loan_data: dict) -> dict:
    """Check application completeness and identify missing/invalid fields"""
    required_fields = {
        "applicant_id": {"type": str, "min_len": 3},
        "age": {"type": int, "min": 18, "max": 100},
        "income": {"type": (int, float), "min": 0},
        "employment_type": {"type": str, "min_len": 1},
        "credit_score": {"type": int, "min": 300, "max": 850},
        "loan_amount": {"type": (int, float), "min": 1000},
        "tenure_months": {"type": int, "min": 6, "max": 360},
        "location": {"type": str, "min_len": 1},
        "existing_liabilities": {"type": (int, float), "min": 0}
    }

    missing_fields = []
    invalid_fields = []
    flags = {}

    for field, rules in required_fields.items():
        value = loan_data.get(field)

        if value is None or (isinstance(value, str) and not value.strip()):
            missing_fields.append(field)
            flags[field] = "MISSING"
        else:
            is_valid = True
            if "min_len" in rules and len(str(value)) < rules["min_len"]:
                is_valid = False
            elif "min" in rules and value < rules["min"]:
                is_valid = False
            elif "max" in rules and value > rules["max"]:
                is_valid = False

            if not is_valid:
                invalid_fields.append(field)
                flags[field] = "INVALID"
            else:
                flags[field] = None

    total_fields = len(required_fields)
    completed_fields = total_fields - len(missing_fields) - len(invalid_fields)
    completeness_percentage = (completed_fields / total_fields) * 100

    return {
        "is_complete": len(missing_fields) == 0 and len(invalid_fields) == 0,
        "completeness_percentage": completeness_percentage,
        "missing_fields": missing_fields,
        "invalid_fields": invalid_fields,
        "flags": flags
    }


def validate_loan_data(loan_data: dict) -> dict:
    """Validate loan data for correctness and consistency"""
    errors = {}
    warnings = []

    applicant_id = loan_data.get("applicant_id", "")
    if not applicant_id or len(applicant_id) < 3:
        errors["applicant_id"] = "Applicant ID must be at least 3 characters"

    age = loan_data.get("age")
    if age and (age < 18 or age > 100):
        errors["age"] = "Age must be between 18 and 100"

    income = loan_data.get("income", 0)
    if income <= 0:
        errors["income"] = "Income must be greater than 0"

    employment_type = loan_data.get("employment_type", "")
    if not employment_type:
        errors["employment_type"] = "Employment type is required"

    credit_score = loan_data.get("credit_score")
    if credit_score and (credit_score < 300 or credit_score > 850):
        errors["credit_score"] = "Credit score must be between 300 and 850"

    loan_amount = loan_data.get("loan_amount", 0)
    if loan_amount <= 0:
        errors["loan_amount"] = "Loan amount must be greater than 0"
    elif loan_amount > income * 5:
        warnings.append(f"Loan amount ({loan_amount}) is more than 5x annual income ({income})")

    tenure = loan_data.get("tenure_months")
    if tenure and (tenure < 6 or tenure > 360):
        errors["tenure_months"] = "Tenure must be between 6 and 360 months"

    location = loan_data.get("location", "")
    if not location:
        errors["location"] = "Location is required"

    liabilities = loan_data.get("existing_liabilities", 0)
    if liabilities < 0:
        errors["existing_liabilities"] = "Existing liabilities cannot be negative"

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }


def get_loan_status(loan_data: dict) -> str:
    """Determine loan status based on weighted scoring"""
    completeness = check_application_completeness(loan_data)
    if not completeness["is_complete"]:
        return "pending"

    if not all([loan_data.get("credit_score"), loan_data.get("income"),
                loan_data.get("loan_amount"), loan_data.get("age")]):
        return "pending"

    credit_score = loan_data["credit_score"]
    income = loan_data.get("income", 1)
    existing_liabilities = loan_data.get("existing_liabilities", 0)
    employment_type = loan_data.get("employment_type", "")
    age = loan_data.get("age", 30)

    income_stability, _ = calculate_income_stability_score(loan_data)
    risk_level, employment_risk_score = calculate_employment_risk(employment_type, age, income)
    credit_summary = get_credit_history_summary(credit_score)

    debt_to_income = (existing_liabilities / max(income, 1)) * 100
    dti_normalized = min(100, debt_to_income) / 100

    weighted_score = (
        (credit_summary["risk"] * 0.3) +
        (employment_risk_score * 0.25) +
        ((100 - income_stability) / 100 * 0.25) +
        (dti_normalized * 0.2)
    )

    approval_threshold = 0.65
    if risk_level == "High":
        approval_threshold += 0.10

    if weighted_score <= 0.40:
        return "approved"
    elif weighted_score >= approval_threshold:
        return "rejected"
    else:
        return "pending"


def calculate_weighted_approval_score(loan_data: dict) -> float:
    """Calculate weighted approval score (0-1)"""
    income = loan_data.get("income", 1)
    existing_liabilities = loan_data.get("existing_liabilities", 0)
    employment_type = loan_data.get("employment_type", "")
    age = loan_data.get("age", 30)
    credit_score = loan_data.get("credit_score", 600)

    income_stability, _ = calculate_income_stability_score(loan_data)
    risk_level, employment_risk_score = calculate_employment_risk(employment_type, age, income)
    credit_summary = get_credit_history_summary(credit_score)

    debt_to_income = (existing_liabilities / max(income, 1)) * 100
    dti_normalized = min(100, debt_to_income) / 100

    weighted_score = (
        (credit_summary["risk"] * 0.3) +
        (employment_risk_score * 0.25) +
        ((100 - income_stability) / 100 * 0.25) +
        (dti_normalized * 0.2)
    )

    return weighted_score
