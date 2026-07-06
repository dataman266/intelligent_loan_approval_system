"""
Configuration file for Bank Loan Agent
Customize decision criteria, UI settings, and AI behavior here
"""

# ============================================================================
# DECISION CRITERIA
# ============================================================================

# Credit Score thresholds
MIN_CREDIT_SCORE_APPROVE = 750  # Minimum score for automatic approval
MAX_CREDIT_SCORE_REJECT = 600   # Below this triggers rejection

# Age requirements
MIN_AGE = 21
MAX_AGE = 100

# Debt-to-Income Ratio thresholds (in percentage)
MAX_DEBT_TO_INCOME_APPROVE = 40  # Maximum DTI for approval
MIN_DEBT_TO_INCOME_REJECT = 60   # Above this triggers rejection

# Loan amount limits
MIN_LOAN_AMOUNT = 1000
MAX_LOAN_AMOUNT = 500000

# Tenure (loan duration) limits in months
MIN_TENURE_MONTHS = 6
MAX_TENURE_MONTHS = 360

# Employment types
EMPLOYMENT_TYPES = ["employed", "self-employed", "student", "unemployed"]

# ============================================================================
# UI CONFIGURATION
# ============================================================================

# Page configuration
PAGE_TITLE = "Bank Loan Agent"
PAGE_ICON = "🏦"
PAGE_LAYOUT = "wide"

# Color scheme
PRIMARY_COLOR = "#667eea"
SECONDARY_COLOR = "#764ba2"
SUCCESS_COLOR = "#d4edda"
WARNING_COLOR = "#fff3cd"
ERROR_COLOR = "#f8d7da"

# ============================================================================
# AI AGENT CONFIGURATION
# ============================================================================

# Claude model to use
CLAUDE_MODEL = "claude-3-5-sonnet-20241022"

# Maximum tokens per response
MAX_TOKENS = 1024

# System prompt template
SYSTEM_PROMPT_TEMPLATE = """You are a helpful Bank Loan Agent. You assist customers with loan applications.
You help collect information about their loan application, answer questions, and provide status updates.
You are professional, friendly, and helpful.

{loan_context}

When the user provides information, acknowledge it and ask for the next piece of information.
When all required information is collected, summarize the application and confirm submission.
Handle follow-up questions about eligibility, payments, and loan terms.
Be encouraging but honest about approval likelihood based on provided information.
"""

# ============================================================================
# FORM CONFIGURATION
# ============================================================================

# Required fields for form submission
REQUIRED_FIELDS = [
    "applicant_id",
    "age",
    "income",
    "employment_type",
    "credit_score",
    "loan_amount",
    "tenure_months",
    "location"
]

# Optional fields
OPTIONAL_FIELDS = [
    "existing_liabilities"
]

# ============================================================================
# DATA EXTRACTION CONFIGURATION
# ============================================================================

# Prompt for extracting data from conversations
DATA_EXTRACTION_PROMPT = """Extract loan application data from this user input: "{user_input}"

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

# ============================================================================
# APPLICATION STATUS RULES
# ============================================================================

# Decision logic - can be customized here
def get_decision_status(loan_data):
    """
    Determine loan application status.
    Returns: 'approved', 'rejected', or 'pending'
    """
    # Check if all required data is present
    if not all([
        loan_data.get("credit_score"),
        loan_data.get("income"),
        loan_data.get("loan_amount"),
        loan_data.get("age")
    ]):
        return "pending"

    credit_score = loan_data["credit_score"]
    age = loan_data["age"]

    # Calculate debt-to-income ratio
    existing_liabilities = loan_data.get("existing_liabilities", 0)
    income = max(loan_data["income"], 1)
    debt_to_income = (existing_liabilities / income) * 100

    # Apply decision rules
    if (credit_score >= MIN_CREDIT_SCORE_APPROVE and
        debt_to_income <= MAX_DEBT_TO_INCOME_APPROVE and
        age >= MIN_AGE):
        return "approved"

    if (credit_score < MAX_CREDIT_SCORE_REJECT or
        debt_to_income > MIN_DEBT_TO_INCOME_REJECT or
        age < MIN_AGE):
        return "rejected"

    return "pending"


# ============================================================================
# CHAT CONFIGURATION
# ============================================================================

# Initial greeting message
INITIAL_GREETING = "Hello, I want to apply for a loan."

# Chat settings
MAX_CHAT_HISTORY = 50  # Maximum messages to retain in chat history
CHAT_INPUT_PLACEHOLDER = "Tell me about your loan application"

# ============================================================================
# PAYMENT CALCULATION
# ============================================================================

# Interest rate factor for monthly payment estimation
# Example: 1.03 = 3% simple interest consideration
INTEREST_RATE_FACTOR = 1.03

# ============================================================================
# SIDEBAR CONFIGURATION
# ============================================================================

# Show/hide sidebar elements
SHOW_APPLICATION_ID = True
SHOW_VIEW_SUMMARY = True
SHOW_NEW_APPLICATION = True
SHOW_PREVIOUS_APPLICATIONS = True
SHOW_APPLICATION_HISTORY = True

# ============================================================================
# VALIDATION RULES
# ============================================================================

def validate_applicant_id(applicant_id):
    """Validate applicant ID format"""
    return applicant_id and len(applicant_id) > 0

def validate_age(age):
    """Validate age"""
    return MIN_AGE <= age <= MAX_AGE

def validate_income(income):
    """Validate income"""
    return income > 0

def validate_credit_score(score):
    """Validate credit score"""
    return 300 <= score <= 850

def validate_loan_amount(amount):
    """Validate loan amount"""
    return MIN_LOAN_AMOUNT <= amount <= MAX_LOAN_AMOUNT

def validate_tenure(months):
    """Validate tenure"""
    return MIN_TENURE_MONTHS <= months <= MAX_TENURE_MONTHS

def validate_location(location):
    """Validate location"""
    return location and len(location) > 0

# ============================================================================
# LOGGING & MONITORING
# ============================================================================

# Enable debug mode (prints extra info)
DEBUG_MODE = False

# Log level: 'DEBUG', 'INFO', 'WARNING', 'ERROR'
LOG_LEVEL = 'INFO'

# ============================================================================
# FEATURE FLAGS
# ============================================================================

# Enable/disable features
FEATURES = {
    "chat_mode": True,
    "form_mode": True,
    "status_display": True,
    "application_history": True,
    "payment_calculator": True,
    "data_export": False,  # Future feature
    "document_upload": False,  # Future feature
}

# ============================================================================
# SAMPLE DATA FOR TESTING
# ============================================================================

SAMPLE_APPLICATIONS = [
    {
        "applicant_id": "SAMPLE001",
        "age": 35,
        "income": 100000,
        "employment_type": "employed",
        "credit_score": 780,
        "loan_amount": 50000,
        "tenure_months": 60,
        "existing_liabilities": 15000,
        "location": "New York, NY"
    },
    {
        "applicant_id": "SAMPLE002",
        "age": 28,
        "income": 45000,
        "employment_type": "employed",
        "credit_score": 550,
        "loan_amount": 80000,
        "tenure_months": 84,
        "existing_liabilities": 30000,
        "location": "Los Angeles, CA"
    },
    {
        "applicant_id": "SAMPLE003",
        "age": 42,
        "income": 120000,
        "employment_type": "self-employed",
        "credit_score": 760,
        "loan_amount": 100000,
        "tenure_months": 120,
        "existing_liabilities": 25000,
        "location": "San Francisco, CA"
    }
]

# ============================================================================
# API SETTINGS
# ============================================================================

# Timeout for API calls (seconds)
API_TIMEOUT = 30

# Retry attempts for API calls
API_RETRY_ATTEMPTS = 3

# ============================================================================
# EXPORT & REPORTING
# ============================================================================

# Report template
REPORT_TEMPLATE = """
LOAN APPLICATION REPORT
=======================

Applicant: {applicant_id}
Date: {application_timestamp}
Application Number: {application_number}

PERSONAL INFORMATION
- Age: {age}
- Income: ${income:,}
- Employment: {employment_type}
- Location: {location}

LOAN DETAILS
- Amount: ${loan_amount:,}
- Tenure: {tenure_months} months
- Credit Score: {credit_score}
- Existing Liabilities: ${existing_liabilities:,}

ASSESSMENT
- Debt-to-Income Ratio: {debt_ratio:.1f}%
- Decision: {status}

Status: {status}
"""
