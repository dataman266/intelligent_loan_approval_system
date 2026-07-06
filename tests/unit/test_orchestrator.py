#!/usr/bin/env python3
"""
Test script to validate the multi-agent orchestration workflow.
Runs test cases matching the business requirements: Happy Path, Medium Risk, High Risk, Edge Cases.
"""

from orchestration_engine import execute_complete_loan_workflow, validate_orchestrated_result
import json


def test_happy_path_approve():
    """
    Test Case 1: Happy Path (Approve)
    Input: Low-risk application (credit 750+, DTI < 30%)
    Expected: All agents called, Decision = Approve, Confidence > 80%
    """
    print("\n" + "="*80)
    print("TEST 1: HAPPY PATH (LOW RISK - APPROVE)")
    print("="*80)

    application_data = {
        "application_id": "TEST-HAPPY-001",
        "applicant_id": "APPL-001",
        "age": 35,
        "income": 120000,
        "employment_type": "Full-time",
        "credit_score": 780,
        "loan_amount": 300000,
        "tenure_months": 360,
        "existing_liabilities": 50000,
        "location": "New York"
    }

    result = execute_complete_loan_workflow(application_data, user_id="test_user")

    print("\n✓ Orchestration Executed")
    print(f"  Status: {result.get('status')}")
    print(f"  Success: {result.get('success')}")

    if result.get("success"):
        print("\n✓ Agent Results:")
        print(f"  - Risk Analysis: {'success' if result.get('risk_analysis', {}).get('success') else 'failed'}")
        print(f"  - Decision: {result.get('decision', {}).get('classification')}")
        print(f"  - Compliance Action: {result.get('compliance', {}).get('action_suggestion', {}).get('action_type')}")

        print("\n✓ Key Metrics:")
        metrics = result.get("key_metrics", {})
        print(f"  - Approval Score: {metrics.get('approval_score'):.2f}")
        print(f"  - Confidence: {metrics.get('confidence_level'):.0f}%")
        print(f"  - Risk Score: {metrics.get('risk_score'):.0f}/100")

        print("\n✓ Summary:")
        print(f"  {result.get('summary')}")

        # Verify expectations
        if result.get('decision', {}).get('classification', '').lower() == 'approve':
            print("\n✅ TEST PASSED: Decision is APPROVE as expected")
            return True
        else:
            print(f"\n❌ TEST FAILED: Expected APPROVE, got {result.get('decision', {}).get('classification')}")
            return False
    else:
        print(f"\n❌ TEST FAILED: {result.get('error')}")
        return False


def test_medium_risk_review():
    """
    Test Case 2: Medium Risk (Review)
    Input: Medium-risk application (credit 700-750, DTI 30-45%)
    Expected: All agents called, Decision = Review, Confidence 60-80%
    """
    print("\n" + "="*80)
    print("TEST 2: MEDIUM RISK (REVIEW)")
    print("="*80)

    application_data = {
        "application_id": "TEST-MEDIUM-001",
        "applicant_id": "APPL-002",
        "age": 42,
        "income": 80000,
        "employment_type": "Self-employed",
        "credit_score": 720,
        "loan_amount": 250000,
        "tenure_months": 240,
        "existing_liabilities": 120000,
        "location": "California"
    }

    result = execute_complete_loan_workflow(application_data, user_id="test_user")

    print("\n✓ Orchestration Executed")
    print(f"  Status: {result.get('status')}")
    print(f"  Success: {result.get('success')}")

    if result.get("success"):
        print("\n✓ Agent Results:")
        print(f"  - Risk Analysis: {'success' if result.get('risk_analysis', {}).get('success') else 'failed'}")
        print(f"  - Decision: {result.get('decision', {}).get('classification')}")
        print(f"  - Compliance Action: {result.get('compliance', {}).get('action_suggestion', {}).get('action_type')}")

        print("\n✓ Key Metrics:")
        metrics = result.get("key_metrics", {})
        print(f"  - Approval Score: {metrics.get('approval_score'):.2f}")
        print(f"  - Confidence: {metrics.get('confidence_level'):.0f}%")
        print(f"  - Risk Score: {metrics.get('risk_score'):.0f}/100")

        print("\n✓ Summary:")
        print(f"  {result.get('summary')}")

        # Verify expectations
        decision = result.get('decision', {}).get('classification', '').lower()
        if decision in ['review', 'request_review']:
            print("\n✅ TEST PASSED: Decision is REVIEW as expected")
            return True
        else:
            print(f"\n❌ TEST FAILED: Expected REVIEW, got {decision}")
            return False
    else:
        print(f"\n❌ TEST FAILED: {result.get('error')}")
        return False


def test_high_risk_reject():
    """
    Test Case 3: High Risk (Reject)
    Input: High-risk application (credit < 650, DTI > 50%)
    Expected: All agents called, Decision = Reject, Confidence > 60%
    """
    print("\n" + "="*80)
    print("TEST 3: HIGH RISK (REJECT)")
    print("="*80)

    application_data = {
        "application_id": "TEST-HIGH-001",
        "applicant_id": "APPL-003",
        "age": 55,
        "income": 50000,
        "employment_type": "Part-time",
        "credit_score": 620,
        "loan_amount": 500000,
        "tenure_months": 180,
        "existing_liabilities": 300000,
        "location": "Texas"
    }

    result = execute_complete_loan_workflow(application_data, user_id="test_user")

    print("\n✓ Orchestration Executed")
    print(f"  Status: {result.get('status')}")
    print(f"  Success: {result.get('success')}")

    if result.get("success"):
        print("\n✓ Agent Results:")
        print(f"  - Risk Analysis: {'success' if result.get('risk_analysis', {}).get('success') else 'failed'}")
        print(f"  - Decision: {result.get('decision', {}).get('classification')}")
        print(f"  - Compliance Action: {result.get('compliance', {}).get('action_suggestion', {}).get('action_type')}")

        print("\n✓ Key Metrics:")
        metrics = result.get("key_metrics", {})
        print(f"  - Approval Score: {metrics.get('approval_score'):.2f}")
        print(f"  - Confidence: {metrics.get('confidence_level'):.0f}%")
        print(f"  - Risk Score: {metrics.get('risk_score'):.0f}/100")

        print("\n✓ Summary:")
        print(f"  {result.get('summary')}")

        # Verify expectations
        decision = result.get('decision', {}).get('classification', '').lower()
        if decision == 'reject':
            print("\n✅ TEST PASSED: Decision is REJECT as expected")
            return True
        else:
            print(f"\n❌ TEST FAILED: Expected REJECT, got {decision}")
            return False
    else:
        print(f"\n❌ TEST FAILED: {result.get('error')}")
        return False


def test_edge_cases():
    """
    Test Case 4: Edge Cases
    Input: Incomplete/anomalous data
    Expected: Agents handle gracefully, decisions explain issues
    """
    print("\n" + "="*80)
    print("TEST 4: EDGE CASES")
    print("="*80)

    application_data = {
        "application_id": "TEST-EDGE-001",
        "applicant_id": "APPL-004",
        "age": 25,
        "income": 35000,
        "employment_type": "Contract",
        "credit_score": 580,
        "loan_amount": 600000,
        "tenure_months": 60,
        "existing_liabilities": 450000,
        "location": "Florida"
    }

    result = execute_complete_loan_workflow(application_data, user_id="test_user")

    print("\n✓ Orchestration Executed")
    print(f"  Status: {result.get('status')}")
    print(f"  Success: {result.get('success')}")

    if result.get("success"):
        print("\n✓ Agent Results:")
        print(f"  - Risk Analysis: {'success' if result.get('risk_analysis', {}).get('success') else 'failed'}")
        print(f"  - Decision: {result.get('decision', {}).get('classification')}")
        print(f"  - Compliance Action: {result.get('compliance', {}).get('action_suggestion', {}).get('action_type')}")

        print("\n✓ Key Metrics:")
        metrics = result.get("key_metrics", {})
        print(f"  - Approval Score: {metrics.get('approval_score'):.2f}")
        print(f"  - Confidence: {metrics.get('confidence_level'):.0f}%")
        print(f"  - Risk Score: {metrics.get('risk_score'):.0f}/100")

        print("\n✓ Summary:")
        print(f"  {result.get('summary')}")

        # Verify edge case handling
        if validate_orchestrated_result(result):
            print("\n✅ TEST PASSED: Edge case handled gracefully with all required fields")
            return True
        else:
            print("\n❌ TEST FAILED: Result missing required fields")
            return False
    else:
        print(f"\n❌ TEST FAILED: {result.get('error')}")
        return False


def main():
    """Run all test cases"""
    print("\n" + "█"*80)
    print("MULTI-AGENT ORCHESTRATION WORKFLOW TEST SUITE")
    print("█"*80)

    tests = [
        ("Happy Path (Approve)", test_happy_path_approve),
        ("Medium Risk (Review)", test_medium_risk_review),
        ("High Risk (Reject)", test_high_risk_reject),
        ("Edge Cases", test_edge_cases)
    ]

    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n❌ EXCEPTION: {str(e)}")
            results[test_name] = False

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 ALL TESTS PASSED - Multi-Agent Orchestration Workflow Validated!")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
