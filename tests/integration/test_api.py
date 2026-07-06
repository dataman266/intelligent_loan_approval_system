#!/usr/bin/env python3
"""
Test the updated FastAPI endpoint with orchestration engine integration
"""

import requests
import json
import sys

API_URL = "http://localhost:8000"

def test_create_application_with_orchestration():
    """Test POST /api/applications with orchestration engine"""
    print("\n" + "="*80)
    print("TEST: Create Application with Orchestration Engine")
    print("="*80)

    app_data = {
        "applicant_id": "TEST-ORCH-001",
        "age": 35,
        "income": 120000,
        "employment_type": "Full-time",
        "credit_score": 750,
        "loan_amount": 300000,
        "tenure_months": 360,
        "existing_liabilities": 50000,
        "location": "New York"
    }

    try:
        response = requests.post(
            f"{API_URL}/api/applications",
            json=app_data,
            timeout=30
        )

        print(f"\nResponse Status: {response.status_code}")

        if response.status_code in [200, 201]:
            result = response.json()
            print("\n✅ Application Created Successfully")
            print(f"  Application ID: {result.get('application_id')}")
            print(f"  Status: {result.get('status')}")
            print(f"  Approval Probability: {result.get('approval_probability')}")
            print(f"  Approval Reason: {result.get('approval_reason')}")

            if result.get('metrics'):
                print("\n  Metrics:")
                metrics = result.get('metrics', {})
                if 'income_stability' in metrics:
                    print(f"    - Income Stability: {metrics['income_stability']}")
                if 'employment_risk' in metrics:
                    print(f"    - Employment Risk: {metrics['employment_risk']}")
                if 'weighted_approval_score' in metrics:
                    print(f"    - Weighted Score: {metrics['weighted_approval_score']}")

            return True
        else:
            print(f"\n❌ Error: {response.status_code}")
            print(f"  Response: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        print(f"\n❌ Could not connect to {API_URL}")
        print("  Is the FastAPI server running? (python -m uvicorn bank_loan_api:app --host 0.0.0.0 --port 8000)")
        return False
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False


def test_get_orchestration_details():
    """Test GET /api/applications/{id}/orchestration"""
    print("\n" + "="*80)
    print("TEST: Get Orchestration Details")
    print("="*80)

    app_id = "TEST-ORCH-001"

    try:
        response = requests.get(
            f"{API_URL}/api/applications/{app_id}/orchestration",
            timeout=10
        )

        print(f"\nResponse Status: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print("\n✅ Orchestration Details Retrieved")
            print(f"  Application ID: {result.get('application_id')}")
            print(f"  Status: {result.get('status')}")
            print(f"  Approval Reason: {result.get('approval_reason')}")
            return True
        else:
            print(f"\n❌ Error: {response.status_code}")
            print(f"  Response: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        print(f"\n❌ Could not connect to {API_URL}")
        return False
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False


def test_health_check():
    """Test health check endpoint"""
    print("\n" + "="*80)
    print("TEST: Health Check")
    print("="*80)

    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        print(f"\nResponse Status: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print("✅ API is healthy")
            print(f"  Status: {result.get('status')}")
            return True
        else:
            print(f"❌ Unhealthy: {response.status_code}")
            return False

    except Exception as e:
        print(f"\n❌ Could not reach API: {str(e)}")
        return False


def main():
    print("\n" + "█"*80)
    print("FASTAPI ORCHESTRATION INTEGRATION TEST")
    print("█"*80)

    # First check if API is running
    if not test_health_check():
        print("\n⚠️  API server is not running. Please start it with:")
        print("  python -m uvicorn bank_loan_api:app --host 0.0.0.0 --port 8000 --reload")
        return False

    # Run tests
    results = {
        "Create Application": test_create_application_with_orchestration(),
        "Get Orchestration Details": test_get_orchestration_details()
    }

    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 ALL API TESTS PASSED!")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
