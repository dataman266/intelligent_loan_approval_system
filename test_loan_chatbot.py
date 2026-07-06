"""
Test script for Loan Chatbot application
Demonstrates the decision logic and data extraction
"""

import json
from datetime import datetime
from anthropic import Anthropic

client = Anthropic()


def test_loan_decision_logic():
    """Test the loan decision engine with various scenarios"""
    print("\n" + "="*60)
    print("LOAN DECISION ENGINE TEST")
    print("="*60 + "\n")

    test_cases = [
        {
            "name": "Strong Application (Should Approve)",
            "data": {
                "applicant_id": "APP001",
                "age": 35,
                "income": 100000,
                "employment_type": "employed",
                "credit_score": 780,
                "loan_amount": 50000,
                "tenure_months": 60,
                "existing_liabilities": 15000,
                "location": "New York, NY"
            },
            "expected": "approved"
        },
        {
            "name": "Weak Credit (Should Reject)",
            "data": {
                "applicant_id": "APP002",
                "age": 28,
                "income": 45000,
                "employment_type": "employed",
                "credit_score": 550,
                "loan_amount": 80000,
                "tenure_months": 84,
                "existing_liabilities": 30000,
                "location": "Los Angeles, CA"
            },
            "expected": "rejected"
        },
        {
            "name": "High Debt Ratio (Should Reject)",
            "data": {
                "applicant_id": "APP003",
                "age": 42,
                "income": 60000,
                "employment_type": "self-employed",
                "credit_score": 700,
                "loan_amount": 100000,
                "tenure_months": 120,
                "existing_liabilities": 50000,
                "location": "Chicago, IL"
            },
            "expected": "rejected"
        },
        {
            "name": "Good Application (Should Approve)",
            "data": {
                "applicant_id": "APP004",
                "age": 38,
                "income": 85000,
                "employment_type": "employed",
                "credit_score": 760,
                "loan_amount": 40000,
                "tenure_months": 48,
                "existing_liabilities": 20000,
                "location": "Boston, MA"
            },
            "expected": "approved"
        },
        {
            "name": "Borderline Application (Should Be Pending)",
            "data": {
                "applicant_id": "APP005",
                "age": 31,
                "income": 70000,
                "employment_type": "employed",
                "credit_score": 700,
                "loan_amount": 45000,
                "tenure_months": 60,
                "existing_liabilities": 18000,
                "location": "Seattle, WA"
            },
            "expected": "pending"
        }
    ]

    def get_decision(loan_data):
        """Apply decision logic"""
        if not all([loan_data.get("credit_score"), loan_data.get("income"),
                    loan_data.get("loan_amount"), loan_data.get("age")]):
            return "pending"

        credit_score = loan_data["credit_score"]
        debt_to_income = (loan_data.get("existing_liabilities", 0) / max(loan_data["income"], 1)) * 100
        age = loan_data["age"]

        if credit_score >= 750 and debt_to_income < 40 and age >= 21:
            return "approved"
        elif credit_score < 600 or debt_to_income > 60 or age < 21:
            return "rejected"
        else:
            return "pending"

    for test in test_cases:
        decision = get_decision(test["data"])
        debt_ratio = (test["data"]["existing_liabilities"] / test["data"]["income"]) * 100

        status = "✅ PASS" if decision == test["expected"] else "❌ FAIL"

        print(f"{status} | {test['name']}")
        print(f"  Applicant: {test['data']['applicant_id']}")
        print(f"  Credit Score: {test['data']['credit_score']}")
        print(f"  Debt-to-Income: {debt_ratio:.1f}%")
        print(f"  Age: {test['data']['age']}")
        print(f"  Expected: {test['expected'].upper()}, Got: {decision.upper()}")
        print()


def test_data_extraction():
    """Test AI-based data extraction from natural language"""
    print("\n" + "="*60)
    print("DATA EXTRACTION TEST")
    print("="*60 + "\n")

    test_inputs = [
        "I'm 28 years old, earning $65000 a year. My credit score is 720. I want to borrow $75000 for 60 months.",
        "My name is John, I'm self-employed, 35 years old with annual income of $120000. Credit score: 750. Need $100000 loan for 84 months.",
        "I'm a student, 22 years old, no income yet. Credit score 600. Want $10000 for education.",
    ]

    for user_input in test_inputs:
        print(f"Input: \"{user_input}\"")

        extraction_prompt = f"""Extract loan application data from this user input: "{user_input}"

    Return JSON with these fields (use null for missing values):
    - age (integer)
    - income (integer)
    - employment_type (string: "employed", "self-employed", "student", "unemployed")
    - credit_score (integer, 300-850)
    - loan_amount (integer)
    - tenure_months (integer)
    - existing_liabilities (integer)

    Return ONLY valid JSON, no other text."""

        try:
            response = client.messages.create(
                model="claude-opus-4-5-20251101-v1:0",
                max_tokens=500,
                messages=[{"role": "user", "content": extraction_prompt}]
            )

            extracted = json.loads(response.content[0].text)
            print(f"Extracted:")
            for key, value in extracted.items():
                if value is not None:
                    print(f"  {key}: {value}")
        except json.JSONDecodeError:
            print("  ERROR: Could not parse response")

        print()


def test_chat_response():
    """Test chat response generation"""
    print("\n" + "="*60)
    print("CHAT RESPONSE TEST")
    print("="*60 + "\n")

    conversation = [
        "Hello, I want to apply for a loan.",
        "I'm 35 years old and earn $80,000 annually.",
        "My credit score is 750.",
    ]

    loan_context = """
Current Loan Application Status:
- Age: Not provided
- Income: Not provided
- Credit Score: Not provided
- Status: pending
"""

    system_prompt = f"""You are a helpful Bank Loan Agent. You assist customers with loan applications.
You help collect information about their loan application, answer questions, and provide status updates.
You are professional, friendly, and helpful.

{loan_context}

When the user provides information, acknowledge it and ask for the next piece of information.
"""

    chat_history = []

    for user_message in conversation:
        print(f"User: {user_message}")

        chat_history.append({"role": "user", "content": user_message})

        response = client.messages.create(
            model="claude-opus-4-5-20251101-v1:0",
            max_tokens=300,
            system=system_prompt,
            messages=chat_history
        )

        assistant_message = response.content[0].text
        chat_history.append({"role": "assistant", "content": assistant_message})

        print(f"Agent: {assistant_message}\n")


def test_monthly_payment_calculation():
    """Test estimated monthly payment calculation"""
    print("\n" + "="*60)
    print("MONTHLY PAYMENT CALCULATION TEST")
    print("="*60 + "\n")

    test_cases = [
        {"amount": 50000, "tenure": 60, "desc": "$50,000 for 60 months"},
        {"amount": 100000, "tenure": 84, "desc": "$100,000 for 84 months"},
        {"amount": 25000, "tenure": 48, "desc": "$25,000 for 48 months"},
    ]

    for test in test_cases:
        monthly_payment = (test["amount"] / test["tenure"]) * 1.03  # 3% interest factor
        annual_payment = monthly_payment * 12

        print(f"{test['desc']}")
        print(f"  Estimated Monthly Payment: ${monthly_payment:,.2f}")
        print(f"  Estimated Annual Payment: ${annual_payment:,.2f}")
        print(f"  Total Paid (approx): ${monthly_payment * test['tenure']:,.2f}")
        print()


def print_sample_application():
    """Print a sample completed application"""
    print("\n" + "="*60)
    print("SAMPLE APPLICATION DATA")
    print("="*60 + "\n")

    sample = {
        "applicant_id": "APPL789456",
        "age": 34,
        "income": 85000,
        "employment_type": "employed",
        "credit_score": 745,
        "loan_amount": 50000,
        "tenure_months": 60,
        "existing_liabilities": 22000,
        "location": "San Francisco, CA",
        "application_timestamp": datetime.now().isoformat(),
        "status": "approved",
        "application_number": "APP-20250701120000-abc123"
    }

    print(json.dumps(sample, indent=2))

    debt_ratio = (sample["existing_liabilities"] / sample["income"]) * 100
    monthly_payment = (sample["loan_amount"] / sample["tenure_months"]) * 1.03

    print(f"\nAssessment Summary:")
    print(f"  Credit Score: {sample['credit_score']} (Excellent)")
    print(f"  Debt-to-Income Ratio: {debt_ratio:.1f}% (Low)")
    print(f"  Age: {sample['age']} (Qualified)")
    print(f"  Estimated Monthly Payment: ${monthly_payment:,.2f}")
    print(f"  Decision: {sample['status'].upper()}")


if __name__ == "__main__":
    print("\n🏦 BANK LOAN CHATBOT - TEST SUITE 🏦\n")

    test_loan_decision_logic()
    test_data_extraction()
    test_chat_response()
    test_monthly_payment_calculation()
    print_sample_application()

    print("\n" + "="*60)
    print("TEST SUITE COMPLETED")
    print("="*60 + "\n")
