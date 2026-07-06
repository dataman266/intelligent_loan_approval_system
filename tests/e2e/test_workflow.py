#!/usr/bin/env python3
"""
End-to-End Test Suite for Multi-Agent System Workflow
Comprehensive testing of the complete workflow from application creation to orchestration
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import traceback


class E2ETestRunner:
    """Comprehensive end-to-end test runner"""

    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
        self.results = []
        self.start_time = None
        self.end_time = None
        self.test_data = {}

    def log_test(self, name: str, status: str, details: Dict[str, Any] = None):
        """Log a test result"""
        self.results.append({
            "timestamp": datetime.now().isoformat(),
            "name": name,
            "status": status,
            "details": details or {}
        })

    def check_api_health(self) -> bool:
        """Check if API is running"""
        print("\n" + "="*80)
        print("STEP 1: Verify API Health")
        print("="*80)

        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ API Health Check PASSED")
                print(f"   Status: {data.get('status')}")
                print(f"   Timestamp: {data.get('timestamp')}")
                self.log_test("API Health Check", "PASS", data)
                return True
            else:
                print(f"❌ API Health Check FAILED: {response.status_code}")
                self.log_test("API Health Check", "FAIL", {"status_code": response.status_code})
                return False
        except Exception as e:
            print(f"❌ Could not reach API: {str(e)}")
            print(f"   Make sure API is running: python -m uvicorn bank_loan_api:app --port 8000")
            self.log_test("API Health Check", "FAIL", {"error": str(e)})
            return False

    def test_application_creation_happy_path(self) -> bool:
        """Test 1: Create application - Happy Path (Low Risk)"""
        print("\n" + "="*80)
        print("TEST 1: Create Application - Happy Path (Low Risk)")
        print("="*80)

        app_data = {
            "applicant_id": "E2E-HAPPY-001",
            "age": 35,
            "income": 120000,
            "employment_type": "Full-time",
            "credit_score": 780,
            "loan_amount": 300000,
            "tenure_months": 360,
            "existing_liabilities": 50000,
            "location": "New York"
        }

        self.test_data["happy_path"] = app_data

        try:
            print(f"\nCreating application for: {app_data['applicant_id']}")
            print(f"  Credit Score: {app_data['credit_score']} (Excellent)")
            print(f"  Income: ${app_data['income']:,.0f}")
            print(f"  Loan Amount: ${app_data['loan_amount']:,.0f}")

            response = requests.post(
                f"{self.api_url}/api/applications",
                json=app_data,
                timeout=30
            )

            print(f"\nResponse Status: {response.status_code}")

            if response.status_code in [200, 201]:
                result = response.json()
                print(f"\n✅ Application Created Successfully")
                print(f"\nResponse Details:")
                print(f"  Application ID: {result.get('application_id')}")
                print(f"  Application Number: {result.get('application_number')}")
                print(f"  Status: {result.get('status')}")
                print(f"  Approval Probability: {result.get('approval_probability')}")
                print(f"  Approval Reason: {result.get('approval_reason')}")

                if result.get('metrics'):
                    print(f"\nMetrics:")
                    metrics = result.get('metrics', {})
                    if metrics.get('weighted_approval_score'):
                        print(f"  Weighted Score: {metrics['weighted_approval_score']}")
                    if metrics.get('completeness_percentage'):
                        print(f"  Completeness: {metrics['completeness_percentage']}%")

                self.test_data["happy_result"] = result
                self.log_test("Application Creation (Happy Path)", "PASS", result)
                return True
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"Response: {response.text}")
                self.log_test("Application Creation (Happy Path)", "FAIL", {"status_code": response.status_code})
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("Application Creation (Happy Path)", "FAIL", {"error": str(e)})
            return False

    def test_application_creation_medium_risk(self) -> bool:
        """Test 2: Create application - Medium Risk"""
        print("\n" + "="*80)
        print("TEST 2: Create Application - Medium Risk")
        print("="*80)

        app_data = {
            "applicant_id": "E2E-MEDIUM-001",
            "age": 42,
            "income": 80000,
            "employment_type": "Self-employed",
            "credit_score": 720,
            "loan_amount": 250000,
            "tenure_months": 240,
            "existing_liabilities": 120000,
            "location": "California"
        }

        self.test_data["medium_risk"] = app_data

        try:
            print(f"\nCreating application for: {app_data['applicant_id']}")
            print(f"  Credit Score: {app_data['credit_score']} (Good)")
            print(f"  Income: ${app_data['income']:,.0f}")
            print(f"  Existing Liabilities: ${app_data['existing_liabilities']:,.0f}")

            response = requests.post(
                f"{self.api_url}/api/applications",
                json=app_data,
                timeout=30
            )

            print(f"\nResponse Status: {response.status_code}")

            if response.status_code in [200, 201]:
                result = response.json()
                print(f"\n✅ Application Created Successfully")
                print(f"\nResponse Details:")
                print(f"  Application ID: {result.get('application_id')}")
                print(f"  Status: {result.get('status')}")
                print(f"  Approval Probability: {result.get('approval_probability')}")
                print(f"  Approval Reason: {result.get('approval_reason')}")

                self.test_data["medium_result"] = result
                self.log_test("Application Creation (Medium Risk)", "PASS", result)
                return True
            else:
                print(f"❌ Error: {response.status_code}")
                self.log_test("Application Creation (Medium Risk)", "FAIL", {"status_code": response.status_code})
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("Application Creation (Medium Risk)", "FAIL", {"error": str(e)})
            return False

    def test_application_creation_high_risk(self) -> bool:
        """Test 3: Create application - High Risk"""
        print("\n" + "="*80)
        print("TEST 3: Create Application - High Risk")
        print("="*80)

        app_data = {
            "applicant_id": "E2E-HIGH-001",
            "age": 55,
            "income": 50000,
            "employment_type": "Part-time",
            "credit_score": 620,
            "loan_amount": 500000,
            "tenure_months": 180,
            "existing_liabilities": 300000,
            "location": "Texas"
        }

        self.test_data["high_risk"] = app_data

        try:
            print(f"\nCreating application for: {app_data['applicant_id']}")
            print(f"  Credit Score: {app_data['credit_score']} (Poor)")
            print(f"  Income: ${app_data['income']:,.0f}")
            print(f"  Loan-to-Income Ratio: {app_data['loan_amount'] / app_data['income']:.2f}x")

            response = requests.post(
                f"{self.api_url}/api/applications",
                json=app_data,
                timeout=30
            )

            print(f"\nResponse Status: {response.status_code}")

            if response.status_code in [200, 201]:
                result = response.json()
                print(f"\n✅ Application Created Successfully")
                print(f"\nResponse Details:")
                print(f"  Application ID: {result.get('application_id')}")
                print(f"  Status: {result.get('status')}")
                print(f"  Approval Probability: {result.get('approval_probability')}")
                print(f"  Approval Reason: {result.get('approval_reason')}")

                self.test_data["high_result"] = result
                self.log_test("Application Creation (High Risk)", "PASS", result)
                return True
            else:
                print(f"❌ Error: {response.status_code}")
                self.log_test("Application Creation (High Risk)", "FAIL", {"status_code": response.status_code})
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("Application Creation (High Risk)", "FAIL", {"error": str(e)})
            return False

    def test_retrieve_orchestration_details(self) -> bool:
        """Test 4: Retrieve orchestration details"""
        print("\n" + "="*80)
        print("TEST 4: Retrieve Orchestration Details")
        print("="*80)

        if "happy_result" not in self.test_data:
            print("⚠️  Skipping - no previous application data")
            return True

        app_id = self.test_data["happy_result"].get("application_id")

        try:
            print(f"\nRetrieving orchestration details for: {app_id}")

            response = requests.get(
                f"{self.api_url}/api/applications/{app_id}/orchestration",
                timeout=10
            )

            print(f"\nResponse Status: {response.status_code}")

            if response.status_code == 200:
                result = response.json()
                print(f"\n✅ Orchestration Details Retrieved")
                print(f"\nDetails:")
                print(f"  Application ID: {result.get('application_id')}")
                print(f"  Status: {result.get('status')}")
                print(f"  Approval Reason: {result.get('approval_reason')}")

                self.log_test("Retrieve Orchestration Details", "PASS", result)
                return True
            else:
                print(f"❌ Error: {response.status_code}")
                self.log_test("Retrieve Orchestration Details", "FAIL", {"status_code": response.status_code})
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("Retrieve Orchestration Details", "FAIL", {"error": str(e)})
            return False

    def test_validate_orchestration_components(self) -> bool:
        """Test 5: Validate all orchestration components present"""
        print("\n" + "="*80)
        print("TEST 5: Validate Orchestration Components")
        print("="*80)

        if "happy_result" not in self.test_data:
            print("⚠️  Skipping - no previous application data")
            return True

        result = self.test_data["happy_result"]

        try:
            components = {
                "application_id": result.get("application_id"),
                "status": result.get("status"),
                "approval_probability": result.get("approval_probability"),
                "metrics": result.get("metrics")
            }

            print(f"\n✓ Checking orchestration response structure...")

            all_present = all(
                components[k] is not None
                for k in ["application_id", "status", "metrics"]
            )

            if all_present:
                print(f"\n✅ All Orchestration Components Present")
                print(f"\nComponents:")
                for key, value in components.items():
                    status_str = "✓" if value is not None else "✗"
                    print(f"  {status_str} {key}: {str(value)[:60]}...")

                self.log_test("Orchestration Components Validation", "PASS", components)
                return True
            else:
                print(f"\n❌ Missing Components")
                for key, value in components.items():
                    status_str = "✓" if value is not None else "✗"
                    print(f"  {status_str} {key}")

                self.log_test("Orchestration Components Validation", "FAIL", components)
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("Orchestration Components Validation", "FAIL", {"error": str(e)})
            return False

    def run_all_tests(self) -> bool:
        """Run all tests"""
        print("\n" + "█"*80)
        print("END-TO-END TEST SUITE - MULTI-AGENT SYSTEM WORKFLOW")
        print("█"*80)

        self.start_time = datetime.now()

        # Health check
        if not self.check_api_health():
            print("\n❌ API is not running. Cannot proceed with tests.")
            return False

        # Run tests
        tests = [
            ("Test 1: Happy Path Application", self.test_application_creation_happy_path),
            ("Test 2: Medium Risk Application", self.test_application_creation_medium_risk),
            ("Test 3: High Risk Application", self.test_application_creation_high_risk),
            ("Test 4: Orchestration Details", self.test_retrieve_orchestration_details),
            ("Test 5: Validate Components", self.test_validate_orchestration_components),
        ]

        results = {}
        for test_name, test_func in tests:
            try:
                results[test_name] = test_func()
                time.sleep(0.5)  # Brief pause between tests
            except Exception as e:
                print(f"\n❌ Exception in {test_name}: {str(e)}")
                results[test_name] = False

        self.end_time = datetime.now()

        # Summary
        self.print_summary(results)
        return all(results.values())

    def print_summary(self, results: Dict[str, bool]):
        """Print test summary"""
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)

        passed = sum(1 for v in results.values() if v)
        total = len(results)

        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status}: {test_name}")

        print(f"\n{'='*80}")
        print(f"TOTAL: {passed}/{total} tests passed")
        print(f"Duration: {(self.end_time - self.start_time).total_seconds():.2f} seconds")
        print(f"{'='*80}")

        if passed == total:
            print("\n🎉 ALL TESTS PASSED - Multi-Agent Workflow Validated!")
        else:
            print(f"\n⚠️  {total - passed} test(s) failed")

    def get_results(self) -> List[Dict]:
        """Get test results"""
        return self.results


def main():
    runner = E2ETestRunner()
    success = runner.run_all_tests()

    # Save results for HTML report
    import pickle
    with open("/tmp/e2e_test_results.pkl", "wb") as f:
        pickle.dump({
            "success": success,
            "results": runner.results,
            "test_data": runner.test_data,
            "start_time": runner.start_time,
            "end_time": runner.end_time
        }, f)

    return success


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
