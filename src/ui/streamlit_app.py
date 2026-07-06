import streamlit as st
import pandas as pd
import json
import requests
from datetime import datetime, timedelta
from anthropic import Anthropic
import uuid
import hashlib
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")
base_url = os.getenv("ANTHROPIC_BASE_URL")

if base_url:
    client = Anthropic(api_key=api_key, base_url=base_url)
else:
    client = Anthropic(api_key=api_key)

# FastAPI backend configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_TIMEOUT = 30

st.set_page_config(
    page_title="Bank Loan Agent",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .loan-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .status-approved {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        padding: 1rem;
        border-radius: 5px;
        color: #155724;
    }
    .status-pending {
        background-color: #fff3cd;
        border: 1px solid #ffeaba;
        padding: 1rem;
        border-radius: 5px;
        color: #856404;
    }
    .status-rejected {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        padding: 1rem;
        border-radius: 5px;
        color: #721c24;
    }
    .form-section {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        border-left: 4px solid #667eea;
    }
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 5px;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 2rem;
    }
    .bot-message {
        background-color: #f5f5f5;
        margin-right: 2rem;
    }

    /* Chat input container styling */
    .chat-input-container {
        display: flex;
        gap: 10px;
        align-items: center;
        margin-top: 1rem;
        padding: 1rem;
        background: #f9fafb;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
    }

    .chat-input-box {
        flex: 1;
        display: flex;
        align-items: center;
    }

    .chat-send-btn {
        flex-shrink: 0;
        display: flex;
        align-items: center;
    }

    /* Custom Send Button Styling - Compact and aligned */
    div[data-testid="stHorizontalBlock"] button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
        color: white !important;
        border: none !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        padding: 8px 16px !important;
        border-radius: 6px !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3) !important;
        height: 38px !important;
        min-height: 38px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        white-space: nowrap !important;
        overflow: visible !important;
    }

    div[data-testid="stHorizontalBlock"] button:hover {
        background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4) !important;
        transform: translateY(-1px) !important;
    }

    div[data-testid="stHorizontalBlock"] button:active {
        transform: translateY(0) !important;
        box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3) !important;
    }

    /* Ensure button text is visible */
    div[data-testid="stHorizontalBlock"] button span {
        font-size: 14px !important;
        color: white !important;
        font-weight: 700 !important;
    }

    /* Input field styling - Compact size */
    input[type="text"] {
        border: 2px solid #e5e7eb !important;
        border-radius: 6px !important;
        padding: 8px 10px !important;
        font-size: 13px !important;
        height: 38px !important;
        min-height: 38px !important;
    }

    input[type="text"]:focus {
        border: 2px solid #10b981 !important;
        box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.1) !important;
    }

    /* Horizontal alignment only - no vertical centering issues */
    div[data-testid="stHorizontalBlock"] {
        align-items: flex-start !important;
    }
    </style>
""", unsafe_allow_html=True)


def call_api(method: str, endpoint: str, data: dict = None, params: dict = None) -> dict:
    """Helper function to call FastAPI backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        headers = {"Content-Type": "application/json"}

        if method.upper() == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=API_TIMEOUT)
        elif method.upper() == "GET":
            response = requests.get(url, params=params, headers=headers, timeout=API_TIMEOUT)
        elif method.upper() == "PUT":
            response = requests.put(url, json=data, headers=headers, timeout=API_TIMEOUT)
        elif method.upper() == "DELETE":
            response = requests.delete(url, headers=headers, timeout=API_TIMEOUT)
        else:
            return {"success": False, "error": "Invalid HTTP method"}

        if response.status_code >= 400:
            return {
                "success": False,
                "error": f"API Error {response.status_code}",
                "detail": response.json() if response.text else "No detail"
            }

        return response.json() if response.text else {"success": True}

    except requests.exceptions.Timeout:
        return {"success": False, "error": "API request timed out"}
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": "Cannot connect to API",
            "hint": f"Make sure FastAPI is running at {API_BASE_URL}"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def initialize_session_state():
    """Initialize all session state variables"""
    if "application_id" not in st.session_state:
        st.session_state.application_id = str(uuid.uuid4())[:8]

    if "loan_data" not in st.session_state:
        st.session_state.loan_data = {
            "applicant_id": "",
            "age": None,
            "income": None,
            "employment_type": "",
            "credit_score": None,
            "loan_amount": None,
            "tenure_months": None,
            "existing_liabilities": None,
            "location": "",
            "application_timestamp": datetime.now().isoformat(),
            "status": "pending",
            "application_number": ""
        }

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "form_step" not in st.session_state:
        st.session_state.form_step = 0

    if "submitted" not in st.session_state:
        st.session_state.submitted = False

    if "applications" not in st.session_state:
        st.session_state.applications = {}

    if "show_summary" not in st.session_state:
        st.session_state.show_summary = False

    if "selected_app_review" not in st.session_state:
        st.session_state.selected_app_review = None


def calculate_income_stability_score(loan_data):
    """Calculate income stability score (0-100)"""
    employment_type = loan_data.get("employment_type", "").lower()
    income = loan_data.get("income", 0)
    loan_amount = loan_data.get("loan_amount", 1)
    existing_liabilities = loan_data.get("existing_liabilities", 0)

    # Base score by employment type
    base_scores = {
        "employed": 75,
        "self-employed": 55,
        "student": 25,
        "unemployed": 5
    }
    base_score = base_scores.get(employment_type, 50)

    # Adjust by income-to-loan ratio
    income_ratio = income / max(loan_amount, 1)
    if income_ratio < 0.5:
        adjustment = -15
    elif income_ratio < 1:
        adjustment = -10
    elif income_ratio < 2:
        adjustment = 0
    else:
        adjustment = 10

    # Adjust by existing liabilities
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


def calculate_employment_risk(employment_type, age, income):
    """Calculate employment risk level and score"""
    employment_type = employment_type.lower()

    # Determine base risk by employment type
    type_risk = {
        "employed": 0.2,
        "self-employed": 0.5,
        "student": 0.8,
        "unemployed": 0.9
    }
    base_risk = type_risk.get(employment_type, 0.5)

    # Adjust by age (25-55 is optimal)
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


def get_credit_history_summary(credit_score):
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


def check_application_completeness(loan_data):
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


def validate_loan_data(loan_data):
    """Validate loan data for correctness and consistency"""
    errors = {}
    warnings = []

    # Applicant ID
    applicant_id = loan_data.get("applicant_id", "")
    if not applicant_id or len(applicant_id) < 3:
        errors["applicant_id"] = "Applicant ID must be at least 3 characters"

    # Age
    age = loan_data.get("age")
    if age and (age < 18 or age > 100):
        errors["age"] = "Age must be between 18 and 100"

    # Income
    income = loan_data.get("income", 0)
    if income <= 0:
        errors["income"] = "Income must be greater than 0"

    # Employment type
    employment_type = loan_data.get("employment_type", "")
    if not employment_type:
        errors["employment_type"] = "Employment type is required"

    # Credit score
    credit_score = loan_data.get("credit_score")
    if credit_score and (credit_score < 300 or credit_score > 850):
        errors["credit_score"] = "Credit score must be between 300 and 850"

    # Loan amount
    loan_amount = loan_data.get("loan_amount", 0)
    if loan_amount <= 0:
        errors["loan_amount"] = "Loan amount must be greater than 0"
    elif loan_amount > income * 5:
        warnings.append(f"Loan amount ({loan_amount}) is more than 5x annual income ({income})")

    # Tenure
    tenure = loan_data.get("tenure_months")
    if tenure and (tenure < 6 or tenure > 360):
        errors["tenure_months"] = "Tenure must be between 6 and 360 months"

    # Location
    location = loan_data.get("location", "")
    if not location:
        errors["location"] = "Location is required"

    # Existing liabilities
    liabilities = loan_data.get("existing_liabilities", 0)
    if liabilities < 0:
        errors["existing_liabilities"] = "Existing liabilities cannot be negative"

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }


def get_loan_status(loan_data):
    """Determine loan status based on weighted scoring"""
    # Check completeness first
    completeness = check_application_completeness(loan_data)
    if not completeness["is_complete"]:
        return "pending"

    if not all([loan_data.get("credit_score"), loan_data.get("income"),
                loan_data.get("loan_amount"), loan_data.get("age")]):
        return "pending"

    # Calculate metrics
    credit_score = loan_data["credit_score"]
    income = loan_data.get("income", 1)
    existing_liabilities = loan_data.get("existing_liabilities", 0)
    employment_type = loan_data.get("employment_type", "")
    age = loan_data.get("age", 30)

    # Calculate scores
    income_stability, _ = calculate_income_stability_score(loan_data)
    risk_level, employment_risk_score = calculate_employment_risk(employment_type, age, income)
    credit_summary = get_credit_history_summary(credit_score)

    # Calculate debt-to-income ratio (0-1 scale)
    debt_to_income = (existing_liabilities / max(income, 1)) * 100
    dti_normalized = min(100, debt_to_income) / 100

    # Weighted approval score calculation
    weighted_score = (
        (credit_summary["risk"] * 0.3) +
        (employment_risk_score * 0.25) +
        ((100 - income_stability) / 100 * 0.25) +
        (dti_normalized * 0.2)
    )

    # Adjust threshold for high risk employment
    approval_threshold = 0.65
    if risk_level == "High":
        approval_threshold += 0.10

    # Make decision
    if weighted_score <= 0.40:
        return "approved"
    elif weighted_score >= approval_threshold:
        return "rejected"
    else:
        return "pending"


def generate_application_number():
    """Generate unique application number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"APP-{timestamp}-{st.session_state.application_id}"


def chat_with_agent(user_message):
    """Send message to Claude and get response"""
    # Build context about current loan application
    loan_context = f"""
Current Loan Application Status:
- Application ID: {st.session_state.loan_data['applicant_id']}
- Age: {st.session_state.loan_data.get('age', 'Not provided')}
- Income: ${st.session_state.loan_data.get('income', 'Not provided')}
- Credit Score: {st.session_state.loan_data.get('credit_score', 'Not provided')}
- Loan Amount: ${st.session_state.loan_data.get('loan_amount', 'Not provided')}
- Tenure: {st.session_state.loan_data.get('tenure_months', 'Not provided')} months
- Status: {st.session_state.loan_data['status']}
"""

    system_prompt = f"""You are a helpful Bank Loan Agent. You assist customers with loan applications.
You help collect information about their loan application, answer questions, and provide status updates.
You are professional, friendly, and helpful.

{loan_context}

When the user provides information, acknowledge it and ask for the next piece of information.
When all required information is collected, summarize the application and confirm submission.
"""

    st.session_state.chat_history.append({
        "role": "user",
        "content": user_message
    })

    response = client.messages.create(
        model="global.anthropic.claude-opus-4-5-20251101-v1:0",
        max_tokens=1024,
        system=system_prompt,
        messages=st.session_state.chat_history
    )

    assistant_message = response.content[0].text
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": assistant_message
    })

    return assistant_message


def extract_data_from_response(user_input):
    """Extract loan data from user input using Claude"""
    extraction_prompt = f"""Extract loan application data from this user input: "{user_input}"

    Return JSON with these fields (use null for missing values):
    - applicant_id
    - age (integer)
    - income (integer)
    - employment_type (string: "employed", "self-employed", "student", "unemployed")
    - credit_score (integer, 300-850)
    - loan_amount (integer)
    - tenure_months (integer)
    - existing_liabilities (integer)
    - location (string: state or city)

    Return ONLY valid JSON, no other text."""

    response = client.messages.create(
        model="global.anthropic.claude-opus-4-5-20251101-v1:0",
        max_tokens=500,
        messages=[{"role": "user", "content": extraction_prompt}]
    )

    try:
        extracted = json.loads(response.content[0].text)
        # Update session state with extracted data
        for key, value in extracted.items():
            if value is not None and key in st.session_state.loan_data:
                st.session_state.loan_data[key] = value
    except json.JSONDecodeError:
        pass


def display_application_status():
    """Display current application status"""
    status = st.session_state.loan_data["status"]

    if status == "approved":
        status_class = "status-approved"
        status_icon = "✅"
        message = "Your loan application has been APPROVED!"
    elif status == "rejected":
        status_class = "status-rejected"
        status_icon = "❌"
        message = "Your loan application has been REJECTED."
    else:
        status_class = "status-pending"
        status_icon = "⏳"
        message = "Your application is under REVIEW."

    st.markdown(f"""
    <div class="{status_class}">
        <h3>{status_icon} Application Status</h3>
        <p><strong>{message}</strong></p>
        <p>Application Number: <strong>{st.session_state.loan_data.get('application_number', 'TBD')}</strong></p>
        <p>Status: <strong>{status.upper()}</strong></p>
        <p>Submitted: <strong>{st.session_state.loan_data.get('application_timestamp', 'N/A')}</strong></p>
    </div>
    """, unsafe_allow_html=True)


def display_application_summary():
    """Display a summary of the application"""
    loan_data = st.session_state.loan_data
    completeness = check_application_completeness(loan_data)

    # Completeness percentage badge
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write("**Application Information**")
    with col2:
        if completeness["is_complete"]:
            st.success(f"✅ {completeness['completeness_percentage']:.0f}% Complete")
        else:
            st.warning(f"⚠️ {completeness['completeness_percentage']:.0f}% Complete")

    summary_data = {
        "Applicant ID": loan_data.get("applicant_id", "—"),
        "Age": f"{loan_data.get('age', '—')} years" if loan_data.get('age') else "—",
        "Annual Income": f"${loan_data.get('income', '—'):,}" if loan_data.get('income') else "—",
        "Employment Type": loan_data.get("employment_type", "—"),
        "Credit Score": loan_data.get("credit_score", "—"),
        "Loan Amount": f"${loan_data.get('loan_amount', '—'):,}" if loan_data.get('loan_amount') else "—",
        "Tenure": f"{loan_data.get('tenure_months', '—')} months" if loan_data.get('tenure_months') else "—",
        "Existing Liabilities": f"${loan_data.get('existing_liabilities', '—'):,}" if loan_data.get('existing_liabilities') else "—",
        "Location": loan_data.get("location", "—"),
    }

    df_summary = pd.DataFrame(list(summary_data.items()), columns=["Field", "Value"])
    st.dataframe(df_summary, use_container_width=True, hide_index=True)

    # Show missing/invalid fields
    if completeness["missing_fields"]:
        st.error(f"❌ Missing fields: {', '.join(completeness['missing_fields'])}")
    if completeness["invalid_fields"]:
        st.error(f"❌ Invalid fields: {', '.join(completeness['invalid_fields'])}")


def display_assessment_details():
    """Display detailed assessment metrics"""
    loan_data = st.session_state.loan_data

    if not check_application_completeness(loan_data)["is_complete"]:
        st.info("ℹ️ Complete all required fields to see assessment details")
        return

    income_stability, stability_desc = calculate_income_stability_score(loan_data)
    risk_level, risk_score = calculate_employment_risk(
        loan_data.get("employment_type", ""),
        loan_data.get("age", 30),
        loan_data.get("income", 0)
    )
    credit_summary = get_credit_history_summary(loan_data.get("credit_score", 600))

    st.subheader("📊 Assessment Metrics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Income Stability",
            f"{income_stability:.0f}%",
            delta=stability_desc,
            delta_color="off"
        )

    with col2:
        risk_color = "inverse" if risk_level == "High" else "off"
        st.metric(
            "Employment Risk",
            risk_level,
            delta=f"Score: {risk_score:.2f}",
            delta_color=risk_color
        )

    with col3:
        st.metric(
            "Credit Status",
            credit_summary["category"],
            delta=credit_summary["description"],
            delta_color="off"
        )

    st.divider()

    # Detailed breakdown
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Income Analysis**")
        income = loan_data.get("income", 0)
        loan_amount = loan_data.get("loan_amount", 0)
        income_ratio = income / max(loan_amount, 1)
        st.write(f"Annual Income: ${income:,.0f}")
        st.write(f"Loan Amount: ${loan_amount:,.0f}")
        st.write(f"Income-to-Loan Ratio: {income_ratio:.2f}x")

    with col2:
        st.markdown("**Financial Health**")
        existing_liabilities = loan_data.get("existing_liabilities", 0)
        debt_to_income = (existing_liabilities / max(income, 1)) * 100
        monthly_income = income / 12
        st.write(f"Existing Liabilities: ${existing_liabilities:,.0f}")
        st.write(f"Debt-to-Income Ratio: {debt_to_income:.1f}%")
        st.write(f"Monthly Income: ${monthly_income:,.0f}")


def load_applications_from_database():
    """Load applications from the database via API"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/applications",
            params={"limit": 100, "offset": 0},
            timeout=API_TIMEOUT,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            data = response.json()
            applications = data.get("data", [])

            # Convert API response to session state format
            for app in applications:
                app_id = app.get("applicant_id", app.get("application_id", ""))
                if app_id and app_id not in st.session_state.applications:
                    st.session_state.applications[app_id] = {
                        "applicant_id": app.get("applicant_id", ""),
                        "age": app.get("age"),
                        "income": app.get("income"),
                        "employment_type": app.get("employment_type", ""),
                        "credit_score": app.get("credit_score"),
                        "loan_amount": app.get("loan_amount"),
                        "tenure_months": app.get("tenure_months"),
                        "existing_liabilities": app.get("existing_liabilities", 0),
                        "location": app.get("location", ""),
                        "status": app.get("status", "pending"),
                        "application_number": app.get("application_number", ""),
                        "application_timestamp": app.get("application_timestamp", ""),
                        "application_id": app.get("application_id", "")
                    }

            return len(applications) > 0
        return False

    except requests.exceptions.ConnectionError:
        return False
    except Exception as e:
        return False


def save_application_status_to_database(application_id: str, status: str):
    """Save application status update back to database"""
    try:
        update_data = {
            "status": status,
            "approval_reason": f"Application {status} by user decision"
        }

        response = requests.put(
            f"{API_BASE_URL}/api/applications/{application_id}",
            json=update_data,
            timeout=API_TIMEOUT,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code in [200, 201]:
            return True
        return False

    except Exception as e:
        st.error(f"⚠️ Status updated locally, but failed to sync to database: {str(e)}")
        return False


def display_all_applications_summary():
    """Display all submitted applications with review status and actions"""

    # Try to load from database first
    has_database_apps = load_applications_from_database()

    if not st.session_state.applications:
        st.warning("📭 No applications submitted yet in this session or database.")
        st.info("""
        **How to Submit Applications:**

        1️⃣ **Via Application Form:**
           - Click on "📝 Application Form" tab
           - Fill in all the required details
           - Click "Submit Application" button
           - Application will be saved to database

        2️⃣ **Via Chat:**
           - Click on "💬 Chat" tab
           - Chat with the AI agent
           - Provide your loan details
           - Complete the conversation
           - Application will be saved to database

        3️⃣ **Load Sample Data (For Demo):**
           - Click button below to load demo applications
        """)

        # Add demo data button for testing
        st.divider()
        if st.button("📊 Load Sample Applications (For Demo)", use_container_width=True):
            # Add sample applications for demonstration
            sample_apps = [
                {
                    "applicant_id": "DEMO-001",
                    "age": 35,
                    "income": 120000,
                    "employment_type": "employed",
                    "credit_score": 780,
                    "loan_amount": 300000,
                    "tenure_months": 60,
                    "existing_liabilities": 50000,
                    "location": "New York, NY",
                    "status": "approved",
                    "application_number": "APP-DEMO-001",
                    "application_timestamp": datetime.now().isoformat(),
                    "application_id": "DEMO-001"
                },
                {
                    "applicant_id": "DEMO-002",
                    "age": 42,
                    "income": 80000,
                    "employment_type": "employed",
                    "credit_score": 720,
                    "loan_amount": 250000,
                    "tenure_months": 60,
                    "existing_liabilities": 120000,
                    "location": "California, CA",
                    "status": "pending",
                    "application_number": "APP-DEMO-002",
                    "application_timestamp": datetime.now().isoformat(),
                    "application_id": "DEMO-002"
                },
                {
                    "applicant_id": "DEMO-003",
                    "age": 28,
                    "income": 50000,
                    "employment_type": "self-employed",
                    "credit_score": 620,
                    "loan_amount": 500000,
                    "tenure_months": 84,
                    "existing_liabilities": 200000,
                    "location": "Texas, TX",
                    "status": "pending",
                    "application_number": "APP-DEMO-003",
                    "application_timestamp": datetime.now().isoformat(),
                    "application_id": "DEMO-003"
                }
            ]

            for app in sample_apps:
                st.session_state.applications[app["applicant_id"]] = app

            st.success("✅ Sample applications loaded! Click View Summary again to see them.")
            st.rerun()
        return

    st.markdown("### 📋 All Submitted Applications")
    st.write(f"Total Applications: **{len(st.session_state.applications)}**")
    st.divider()

    # Create tabs for different statuses
    tab_all, tab_approved, tab_pending, tab_rejected = st.tabs([
        "📊 All",
        "✅ Auto-Approved",
        "⏳ Needs Review",
        "❌ Rejected"
    ])

    # Filter applications by status
    auto_approved = {}
    needs_review = {}
    rejected = {}

    for app_id, app_data in st.session_state.applications.items():
        status = app_data.get("status", "pending")
        if status == "approved":
            auto_approved[app_id] = app_data
        elif status == "rejected":
            rejected[app_id] = app_data
        else:
            needs_review[app_id] = app_data

    # ALL APPLICATIONS TAB
    with tab_all:
        st.subheader("All Applications")
        if st.session_state.applications:
            # Create a summary table
            table_data = []
            for app_id, app_data in st.session_state.applications.items():
                status = app_data.get("status", "pending")
                status_icon = "✅" if status == "approved" else "⏳" if status == "pending" else "❌"
                review_type = "Auto-Approved" if status == "approved" else "Manual Review Needed" if status == "pending" else "Rejected"

                table_data.append({
                    "Applicant ID": app_data.get("applicant_id", "N/A"),
                    "Status": f"{status_icon} {status.upper()}",
                    "Review Type": review_type,
                    "Loan Amount": f"${app_data.get('loan_amount', 0):,}",
                    "Credit Score": app_data.get("credit_score", "N/A"),
                    "Submitted": app_data.get("application_timestamp", "N/A")[:10]
                })

            df = pd.DataFrame(table_data)
            st.dataframe(df, use_container_width=True, hide_index=True)

    # AUTO-APPROVED TAB
    with tab_approved:
        st.subheader(f"✅ Auto-Approved Applications ({len(auto_approved)})")
        if auto_approved:
            for app_id, app_data in auto_approved.items():
                with st.container(border=True):
                    col1, col2, col3 = st.columns([2, 1, 1])

                    with col1:
                        st.markdown(f"**{app_data.get('applicant_id', 'N/A')}**")
                        st.caption(f"Loan: ${app_data.get('loan_amount', 0):,} | Credit: {app_data.get('credit_score', 'N/A')}")

                    with col2:
                        st.metric("Status", "✅ Approved", delta="Automated", delta_color="off")

                    with col3:
                        if st.button("👁️ View Details", key=f"view_{app_id}_approved"):
                            st.session_state.selected_app = app_id
        else:
            st.info("No auto-approved applications yet.")

    # NEEDS REVIEW TAB
    with tab_pending:
        st.subheader(f"⏳ Needs Manual Review ({len(needs_review)})")
        if needs_review:
            for app_id, app_data in needs_review.items():
                with st.container(border=True):
                    # Top row: Applicant info
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        st.markdown(f"**Applicant: {app_data.get('applicant_id', 'N/A')}**")
                        st.caption(f"💰 Loan: ${app_data.get('loan_amount', 0):,} | 📊 Credit: {app_data.get('credit_score', 'N/A')}")
                    with col2:
                        st.metric("Status", "⏳ Pending", delta="Manual Review", delta_color="off")
                    with col3:
                        if st.button("👁️ View Details", key=f"view_{app_id}", use_container_width=True):
                            st.session_state.selected_app_review = app_id

                    # Bottom row: Action buttons
                    st.divider()
                    action_col1, action_col2, action_col3 = st.columns([1, 1, 1])

                    with action_col1:
                        if st.button("✅ APPROVE", key=f"approve_{app_id}", use_container_width=True, help="Approve this loan application"):
                            st.session_state.applications[app_id]["status"] = "approved"
                            if save_application_status_to_database(app_id, "approved"):
                                st.success(f"✅ Application {app_data.get('applicant_id')} approved and saved to database!")
                            else:
                                st.warning(f"✅ Application marked approved locally (database sync pending)")
                            st.rerun()

                    with action_col2:
                        if st.button("❌ REJECT", key=f"reject_{app_id}", use_container_width=True, help="Reject this loan application"):
                            st.session_state.applications[app_id]["status"] = "rejected"
                            if save_application_status_to_database(app_id, "rejected"):
                                st.error(f"❌ Application {app_data.get('applicant_id')} rejected and saved to database!")
                            else:
                                st.warning(f"❌ Application marked rejected locally (database sync pending)")
                            st.rerun()

                    with action_col3:
                        st.write("")  # Placeholder for alignment
        else:
            st.info("No applications pending review.")

    # REJECTED TAB
    with tab_rejected:
        st.subheader(f"❌ Rejected Applications ({len(rejected)})")
        if rejected:
            for app_id, app_data in rejected.items():
                with st.container(border=True):
                    col1, col2, col3 = st.columns([2, 1, 1])

                    with col1:
                        st.markdown(f"**{app_data.get('applicant_id', 'N/A')}**")
                        st.caption(f"Loan: ${app_data.get('loan_amount', 0):,} | Credit: {app_data.get('credit_score', 'N/A')}")

                    with col2:
                        st.metric("Status", "❌ Rejected", delta="Decision Final", delta_color="off")

                    with col3:
                        if st.button("👁️ View Details", key=f"view_{app_id}_rejected"):
                            st.session_state.selected_app = app_id
        else:
            st.info("No rejected applications.")

    # Display detailed view if selected
    if "selected_app_review" in st.session_state and st.session_state.selected_app_review:
        st.divider()
        st.subheader("📝 Application Details for Review")
        app_id = st.session_state.selected_app_review
        app_data = st.session_state.applications[app_id]

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Applicant", app_data.get("applicant_id", "N/A"))
        with col2:
            st.metric("Age", f"{app_data.get('age', 'N/A')} years")
        with col3:
            st.metric("Credit Score", app_data.get("credit_score", "N/A"))

        st.divider()

        detail_data = {
            "Annual Income": f"${app_data.get('income', 0):,}",
            "Employment Type": app_data.get("employment_type", "N/A"),
            "Loan Amount": f"${app_data.get('loan_amount', 0):,}",
            "Tenure": f"{app_data.get('tenure_months', 'N/A')} months",
            "Existing Liabilities": f"${app_data.get('existing_liabilities', 0):,}",
            "Location": app_data.get("location", "N/A"),
            "Status": app_data.get("status", "pending").upper(),
            "Submitted": app_data.get("application_timestamp", "N/A")
        }

        df_detail = pd.DataFrame(list(detail_data.items()), columns=["Field", "Value"])
        st.dataframe(df_detail, use_container_width=True, hide_index=True)

        # Review action buttons
        if app_data.get("status") == "pending":
            st.divider()
            with st.container(border=True):
                st.subheader("🔍 Make a Decision")
                st.write("Choose to approve or reject this loan application:")

                col_space1, col_approve, col_space2, col_reject, col_space3 = st.columns([0.5, 2, 0.5, 2, 0.5])

                with col_approve:
                    if st.button("✅ APPROVE\nApplication", use_container_width=True, key=f"final_approve_{app_id}", help="Approve this loan application and save to database"):
                        st.session_state.applications[app_id]["status"] = "approved"
                        if save_application_status_to_database(app_id, "approved"):
                            st.success("✅ Application approved and saved to database successfully!")
                        else:
                            st.warning("✅ Application approved locally (database sync pending)")
                        st.session_state.selected_app_review = None
                        st.rerun()

                with col_reject:
                    if st.button("❌ REJECT\nApplication", use_container_width=True, key=f"final_reject_{app_id}", help="Reject this loan application and save to database"):
                        st.session_state.applications[app_id]["status"] = "rejected"
                        if save_application_status_to_database(app_id, "rejected"):
                            st.error("❌ Application rejected and saved to database!")
                        else:
                            st.warning("❌ Application rejected locally (database sync pending)")
                        st.session_state.selected_app_review = None
                        st.rerun()


def main():
    initialize_session_state()

    # Header
    st.markdown("""
    <div class="loan-container">
        <h1>🏦 Bank Loan Agent</h1>
        <p>Your AI-powered loan application assistant</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.title("Application Dashboard")
        st.divider()

        if st.session_state.loan_data["applicant_id"]:
            st.write(f"**Application ID:** {st.session_state.application_id}")

        st.subheader("Options")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📋 View Summary", use_container_width=True):
                st.session_state.show_summary = True
        with col2:
            if st.button("🔄 New Application", use_container_width=True):
                st.session_state.submitted = False
                st.session_state.loan_data = {
                    "applicant_id": "",
                    "age": None,
                    "income": None,
                    "employment_type": "",
                    "credit_score": None,
                    "loan_amount": None,
                    "tenure_months": None,
                    "existing_liabilities": None,
                    "location": "",
                    "application_timestamp": datetime.now().isoformat(),
                    "status": "pending",
                    "application_number": ""
                }
                st.session_state.chat_history = []
                st.rerun()

        st.divider()
        st.subheader("Previous Applications")
        if st.session_state.applications:
            for app_id, app_data in st.session_state.applications.items():
                with st.expander(f"{app_data.get('application_number', app_id)}"):
                    status = app_data.get("status", "pending")
                    status_color = {
                        "approved": "🟢",
                        "rejected": "🔴",
                        "pending": "🟡"
                    }.get(status, "⚪")

                    st.write(f"**Status:** {status_color} {status.upper()}")
                    st.write(f"**Applicant:** {app_data.get('applicant_id', 'N/A')}")
                    st.write(f"**Loan Amount:** ${app_data.get('loan_amount', 0):,}")
                    st.write(f"**Submitted:** {app_data.get('application_timestamp', 'N/A')}")

    # Show summary modal if requested
    if st.session_state.show_summary:
        st.write("---")
        st.subheader("📋 All Applications Dashboard")

        col1, col2 = st.columns([0.9, 0.1])
        with col2:
            if st.button("✕ Close", use_container_width=True):
                st.session_state.show_summary = False
                st.rerun()

        # Display all applications with review functionality
        display_all_applications_summary()

        st.write("---")

    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "📝 Application Form", "✅ Status"])

    with tab1:
        st.subheader("Loan Application Chat")
        st.write("Chat with our AI agent to apply for a loan. Just tell us about your loan needs!")

        # Display chat history
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.chat_history:
                if message["role"] == "user":
                    st.markdown(f"""
                    <div class="chat-message user-message">
                        <strong>You:</strong> {message['content']}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-message bot-message">
                        <strong>Agent:</strong> {message['content']}
                    </div>
                    """, unsafe_allow_html=True)

        st.divider()

        # Add JavaScript to handle Enter key in chat input
        st.markdown("""
        <script>
        document.addEventListener('DOMContentLoaded', function() {
            const inputs = document.querySelectorAll('input[type="text"]');
            inputs.forEach(input => {
                if (input.placeholder && input.placeholder.includes('Tell me about')) {
                    input.addEventListener('keypress', function(event) {
                        if (event.key === 'Enter' && !event.shiftKey) {
                            event.preventDefault();
                            // Find and click the send button
                            const buttons = document.querySelectorAll('button');
                            buttons.forEach(btn => {
                                if (btn.innerText.includes('✉️') || btn.title.includes('Send')) {
                                    btn.click();
                                }
                            });
                        }
                    });
                }
            });
        });
        </script>
        """, unsafe_allow_html=True)

        # Chat input with perfect horizontal alignment and styling
        input_container = st.container(border=False)
        with input_container:
            col_input, col_submit = st.columns([0.93, 0.07], gap="small")

            with col_input:
                user_input = st.text_input(
                    "Type your message...",
                    placeholder="Tell me about your loan application",
                    key="chat_input",
                    label_visibility="collapsed",
                    max_chars=500
                )

            with col_submit:
                # Create a compact send button
                send_button = st.button(
                    "Send",
                    use_container_width=True,
                    key="send_btn",
                    help="Send message or press Enter",
                    type="primary"
                )

        if send_button and user_input:
            # Extract data from user input
            extract_data_from_response(user_input)

            # Get chat response
            bot_response = chat_with_agent(user_input)

            # Update status based on collected data
            st.session_state.loan_data["status"] = get_loan_status(st.session_state.loan_data)

            # Clear the input by rerunning
            st.rerun()

        # Initial greeting
        if not st.session_state.chat_history:
            initial_message = chat_with_agent(
                "Hello, I want to apply for a loan."
            )
            st.rerun()

    with tab2:
        st.subheader("Loan Application Form")
        st.write("Fill in your details to apply for a loan:")

        with st.form("loan_application_form"):
            form_col1, form_col2 = st.columns(2)

            with form_col1:
                st.markdown('<div class="form-section">', unsafe_allow_html=True)
                st.write("**Personal Information**")

                applicant_id = st.text_input(
                    "Applicant ID",
                    value=st.session_state.loan_data.get("applicant_id", ""),
                    placeholder="e.g., APPL123456"
                )

                age = st.number_input(
                    "Age",
                    min_value=18,
                    max_value=100,
                    value=st.session_state.loan_data.get("age") or 25
                )

                income = st.number_input(
                    "Annual Income ($)",
                    min_value=0,
                    value=st.session_state.loan_data.get("income") or 50000,
                    step=1000
                )

                employment = st.selectbox(
                    "Employment Type",
                    ["employed", "self-employed", "student", "unemployed"],
                    index=0
                )

                st.markdown('</div>', unsafe_allow_html=True)

            with form_col2:
                st.markdown('<div class="form-section">', unsafe_allow_html=True)
                st.write("**Loan Details**")

                credit_score = st.slider(
                    "Credit Score",
                    min_value=300,
                    max_value=850,
                    value=st.session_state.loan_data.get("credit_score") or 700,
                    step=10
                )

                loan_amount = st.number_input(
                    "Loan Amount ($)",
                    min_value=1000,
                    value=st.session_state.loan_data.get("loan_amount") or 100000,
                    step=5000
                )

                tenure = st.number_input(
                    "Tenure (Months)",
                    min_value=6,
                    max_value=360,
                    value=st.session_state.loan_data.get("tenure_months") or 60,
                    step=6
                )

                location = st.text_input(
                    "Location (City/State)",
                    value=st.session_state.loan_data.get("location", ""),
                    placeholder="e.g., San Francisco, CA"
                )

                st.markdown('</div>', unsafe_allow_html=True)

            form_col3, form_col4 = st.columns(2)

            with form_col3:
                st.markdown('<div class="form-section">', unsafe_allow_html=True)
                st.write("**Financial Information**")

                liabilities = st.number_input(
                    "Existing Liabilities ($)",
                    min_value=0,
                    value=st.session_state.loan_data.get("existing_liabilities") or 0,
                    step=1000
                )

                st.markdown('</div>', unsafe_allow_html=True)

            submitted = st.form_submit_button("Submit Application", use_container_width=True)

            if submitted:
                # Prepare application data
                app_data = {
                    "applicant_id": applicant_id,
                    "age": age,
                    "income": income,
                    "employment_type": employment,
                    "credit_score": credit_score,
                    "loan_amount": loan_amount,
                    "tenure_months": tenure,
                    "existing_liabilities": liabilities,
                    "location": location
                }

                # Call FastAPI backend to create application
                with st.spinner("Processing application..."):
                    api_response = call_api("POST", "/api/applications", data=app_data)

                if not api_response.get("success", False):
                    # Handle API error
                    error = api_response.get("error", "Unknown error")
                    detail = api_response.get("detail", {})

                    st.error(f"❌ Error: {error}")

                    if isinstance(detail, dict):
                        if "errors" in detail:
                            st.error("Validation errors:")
                            for field, err_msg in detail["errors"].items():
                                st.error(f"  • {field}: {err_msg}")
                        if "missing_fields" in detail:
                            st.warning(f"Missing fields: {', '.join(detail['missing_fields'])}")
                        if "invalid_fields" in detail:
                            st.warning(f"Invalid fields: {', '.join(detail['invalid_fields'])}")
                        if "message" in detail:
                            st.info(detail["message"])
                else:
                    # Success - update session state with API response
                    st.session_state.loan_data = {
                        "applicant_id": applicant_id,
                        "age": age,
                        "income": income,
                        "employment_type": employment,
                        "credit_score": credit_score,
                        "loan_amount": loan_amount,
                        "tenure_months": tenure,
                        "existing_liabilities": liabilities,
                        "location": location,
                        "status": api_response.get("status", "pending"),
                        "application_number": api_response.get("application_number", ""),
                        "application_timestamp": api_response.get("application_timestamp", datetime.now().isoformat()),
                        "application_id": api_response.get("application_id", applicant_id)
                    }

                    # Save to applications history
                    st.session_state.applications[applicant_id] = st.session_state.loan_data.copy()
                    st.session_state.submitted = True

                    st.success("✅ Application submitted successfully!")
                    st.info(f"Application Status: **{api_response.get('status', 'pending').upper()}**")

    with tab3:
        st.subheader("Application Status")

        if st.session_state.submitted or st.session_state.loan_data.get("applicant_id"):
            display_application_status()

            st.divider()

            st.subheader("Application Details")
            display_application_summary()

            st.divider()

            # Show assessment details
            display_assessment_details()

            st.divider()

            # Show decision details
            loan_data = st.session_state.loan_data

            st.subheader("Decision Analysis")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Credit Score",
                    f"{loan_data.get('credit_score', 'N/A')}",
                    delta="Good" if loan_data.get('credit_score', 0) >= 750 else ("Poor" if loan_data.get('credit_score', 0) < 600 else "Fair")
                )

            with col2:
                if loan_data.get('income') and loan_data.get('existing_liabilities'):
                    debt_ratio = (loan_data['existing_liabilities'] / loan_data['income']) * 100
                    st.metric(
                        "Debt-to-Income Ratio",
                        f"{debt_ratio:.1f}%",
                        delta="Low" if debt_ratio < 40 else ("High" if debt_ratio > 60 else "Moderate")
                    )
                else:
                    st.metric("Debt-to-Income Ratio", "N/A")

            with col3:
                monthly_payment = (loan_data.get('loan_amount', 0) / max(loan_data.get('tenure_months', 1), 1)) * 1.03
                st.metric(
                    "Est. Monthly Payment",
                    f"${monthly_payment:,.0f}",
                    delta="Monthly"
                )
        else:
            st.info("📝 Please submit an application to see its status. You can either:\n1. Fill out the form in the 'Application Form' tab, or\n2. Chat with our agent in the 'Chat' tab")


if __name__ == "__main__":
    main()
