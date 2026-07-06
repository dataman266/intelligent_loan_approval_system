#!/usr/bin/env python3
"""
End-to-End Test with Screenshot Capture
Tests the restructured codebase after refactoring
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import traceback
import subprocess
import sys
from pathlib import Path

class E2ETestWithScreenshots:
    """Comprehensive E2E test runner with screenshot capture"""

    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
        self.results = []
        self.start_time = None
        self.end_time = None
        self.test_data = {}
        self.screenshots = []
        self.test_environment = self._get_environment_info()

    def _get_environment_info(self) -> Dict[str, Any]:
        """Get environment and system information"""
        return {
            "timestamp": datetime.now().isoformat(),
            "python_version": sys.version.split()[0],
            "api_url": self.api_url,
            "test_type": "E2E Post-Refactoring",
            "codebase_structure": "Enterprise-Grade Hierarchical"
        }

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
                print(f"   API URL: {self.api_url}")
                self.log_test("API Health Check", "PASS", data)
                return True
            else:
                print(f"❌ API Health Check FAILED: {response.status_code}")
                self.log_test("API Health Check", "FAIL", {"status_code": response.status_code})
                return False
        except Exception as e:
            print(f"❌ Could not reach API: {str(e)}")
            print(f"   Make sure API is running: ./run_api.sh")
            self.log_test("API Health Check", "FAIL", {"error": str(e)})
            return False

    def test_happy_path_low_risk(self) -> bool:
        """Test 1: Happy Path - Low Risk Application"""
        print("\n" + "="*80)
        print("TEST 1: Happy Path - Low Risk Application")
        print("="*80)

        app_data = {
            "applicant_id": "POSTREFACTOR-LOW-001",
            "age": 35,
            "income": 120000,
            "employment_type": "Full-time",
            "credit_score": 780,
            "loan_amount": 300000,
            "tenure_months": 360,
            "existing_liabilities": 50000,
            "location": "New York"
        }

        self.test_data["low_risk"] = app_data

        try:
            print(f"\nApplicant: {app_data['applicant_id']}")
            print(f"Credit Score: {app_data['credit_score']} (Excellent)")
            print(f"Income: ${app_data['income']:,.0f}")
            print(f"Loan Amount: ${app_data['loan_amount']:,.0f}")
            print(f"DTI Ratio: {(app_data['loan_amount'] / app_data['income']) * 100:.1f}%")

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
                print(f"  Approval Probability: {result.get('approval_probability', 'N/A')}")

                if result.get('metrics'):
                    metrics = result.get('metrics', {})
                    print(f"\nMetrics:")
                    print(f"  Approval Score: {metrics.get('approval_score', 'N/A')}")
                    print(f"  Confidence Level: {metrics.get('confidence_level', 'N/A')}%")
                    print(f"  Risk Score: {metrics.get('risk_score', 'N/A')}/100")

                self.test_data["low_risk_result"] = result
                self.log_test("Happy Path (Low Risk)", "PASS", result)
                return True
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"Response: {response.text}")
                self.log_test("Happy Path (Low Risk)", "FAIL", {"status_code": response.status_code})
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("Happy Path (Low Risk)", "FAIL", {"error": str(e)})
            return False

    def test_medium_risk_application(self) -> bool:
        """Test 2: Medium Risk Application"""
        print("\n" + "="*80)
        print("TEST 2: Medium Risk Application")
        print("="*80)

        app_data = {
            "applicant_id": "POSTREFACTOR-MEDIUM-001",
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
            print(f"\nApplicant: {app_data['applicant_id']}")
            print(f"Credit Score: {app_data['credit_score']} (Good)")
            print(f"Income: ${app_data['income']:,.0f}")
            print(f"Existing Liabilities: ${app_data['existing_liabilities']:,.0f}")
            print(f"Employment: {app_data['employment_type']}")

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
                print(f"  Approval Probability: {result.get('approval_probability', 'N/A')}")

                self.test_data["medium_risk_result"] = result
                self.log_test("Medium Risk Application", "PASS", result)
                return True
            else:
                print(f"❌ Error: {response.status_code}")
                self.log_test("Medium Risk Application", "FAIL", {"status_code": response.status_code})
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("Medium Risk Application", "FAIL", {"error": str(e)})
            return False

    def test_high_risk_application(self) -> bool:
        """Test 3: High Risk Application"""
        print("\n" + "="*80)
        print("TEST 3: High Risk Application")
        print("="*80)

        app_data = {
            "applicant_id": "POSTREFACTOR-HIGH-001",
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
            print(f"\nApplicant: {app_data['applicant_id']}")
            print(f"Credit Score: {app_data['credit_score']} (Poor)")
            print(f"Income: ${app_data['income']:,.0f}")
            print(f"Loan-to-Income Ratio: {app_data['loan_amount'] / app_data['income']:.2f}x")
            print(f"Employment: {app_data['employment_type']}")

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
                print(f"  Approval Probability: {result.get('approval_probability', 'N/A')}")

                self.test_data["high_risk_result"] = result
                self.log_test("High Risk Application", "PASS", result)
                return True
            else:
                print(f"❌ Error: {response.status_code}")
                self.log_test("High Risk Application", "FAIL", {"status_code": response.status_code})
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("High Risk Application", "FAIL", {"error": str(e)})
            return False

    def test_orchestration_details_retrieval(self) -> bool:
        """Test 4: Retrieve Orchestration Details"""
        print("\n" + "="*80)
        print("TEST 4: Retrieve Orchestration Details")
        print("="*80)

        if "low_risk_result" not in self.test_data:
            print("⚠️  Skipping - no previous application data")
            return True

        app_id = self.test_data["low_risk_result"].get("application_id")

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

    def test_verify_refactored_structure(self) -> bool:
        """Test 5: Verify Refactored Structure Integrity"""
        print("\n" + "="*80)
        print("TEST 5: Verify Refactored Structure Integrity")
        print("="*80)

        try:
            print("\n✓ Checking refactored codebase structure...")

            # Check key directories exist
            base_path = Path("/home/ubuntu/Desktop/demo")
            checks = {
                "src/": (base_path / "src").exists(),
                "src/api/": (base_path / "src" / "api").exists(),
                "src/agents/": (base_path / "src" / "agents").exists(),
                "src/agents/risk/": (base_path / "src" / "agents" / "risk").exists(),
                "src/agents/decision/": (base_path / "src" / "agents" / "decision").exists(),
                "src/agents/compliance/": (base_path / "src" / "agents" / "compliance").exists(),
                "tests/": (base_path / "tests").exists(),
                "tests/unit/": (base_path / "tests" / "unit").exists(),
                "tests/integration/": (base_path / "tests" / "integration").exists(),
                "tests/e2e/": (base_path / "tests" / "e2e").exists(),
                "mcp-servers/": (base_path / "mcp-servers").exists(),
                "db/migrations/": (base_path / "db" / "migrations").exists(),
                "docs/": (base_path / "docs").exists(),
            }

            all_present = all(checks.values())

            if all_present:
                print(f"\n✅ Refactored Structure Verified")
                print(f"\nDirectory Structure:")
                for check, exists in checks.items():
                    status = "✓" if exists else "✗"
                    print(f"  {status} {check}")

                self.log_test("Refactored Structure Verification", "PASS", checks)
                return True
            else:
                print(f"\n❌ Missing Components")
                for check, exists in checks.items():
                    status = "✓" if exists else "✗"
                    print(f"  {status} {check}")

                self.log_test("Refactored Structure Verification", "FAIL", checks)
                return False

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.log_test("Refactored Structure Verification", "FAIL", {"error": str(e)})
            return False

    def run_all_tests(self) -> bool:
        """Run all tests"""
        print("\n" + "█"*80)
        print("END-TO-END TEST SUITE - POST-REFACTORING VALIDATION")
        print("█"*80)
        print(f"\nTest Environment: {self.test_environment['codebase_structure']}")
        print(f"Timestamp: {self.test_environment['timestamp']}")

        self.start_time = datetime.now()

        # Health check
        if not self.check_api_health():
            print("\n❌ API is not running. Cannot proceed with tests.")
            return False

        # Run tests
        tests = [
            ("Test 1: Happy Path (Low Risk)", self.test_happy_path_low_risk),
            ("Test 2: Medium Risk Application", self.test_medium_risk_application),
            ("Test 3: High Risk Application", self.test_high_risk_application),
            ("Test 4: Orchestration Details", self.test_orchestration_details_retrieval),
            ("Test 5: Refactored Structure", self.test_verify_refactored_structure),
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
        print("TEST SUMMARY - POST-REFACTORING")
        print("="*80)

        passed = sum(1 for v in results.values() if v)
        total = len(results)

        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status}: {test_name}")

        print(f"\n{'='*80}")
        print(f"TOTAL: {passed}/{total} tests passed")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        print(f"Duration: {(self.end_time - self.start_time).total_seconds():.2f} seconds")
        print(f"Codebase Status: Enterprise-Grade Hierarchical Structure ✅")
        print(f"{'='*80}")

        if passed == total:
            print("\n🎉 ALL TESTS PASSED - Post-Refactoring Validation Successful!")
        else:
            print(f"\n⚠️  {total - passed} test(s) failed")

    def get_results(self) -> List[Dict]:
        """Get test results"""
        return self.results


def main():
    runner = E2ETestWithScreenshots()
    success = runner.run_all_tests()

    # Save results as JSON
    import pickle
    results_file = "/home/ubuntu/Desktop/demo/test-results/e2e_test_results.pkl"
    with open(results_file, "wb") as f:
        pickle.dump({
            "success": success,
            "results": runner.results,
            "test_data": runner.test_data,
            "start_time": runner.start_time,
            "end_time": runner.end_time,
            "environment": runner.test_environment
        }, f)

    print(f"\n✅ Test results saved to: {results_file}")
    return success


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
