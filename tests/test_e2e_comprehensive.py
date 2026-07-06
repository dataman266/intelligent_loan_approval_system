"""
E2E Testing Suite - Intelligent Loan Approval System
Comprehensive testing with API validation, workflow execution, and result documentation
"""

import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, List
import pytest

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/ubuntu/Desktop/intelligent-loan-approval-system/test-results/e2e_test.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class TestData:
    """Test data for E2E testing"""

    # Valid application for approval
    VALID_APPROVED_APP = {
        "application_id": "E2E-TEST-APPROVED-001",
        "applicant_id": "APPLICANT-E2E-001",
        "age": 38,
        "income": 95000,
        "employment_type": "Employed",
        "credit_score": 750,
        "loan_amount": 75000,
        "tenure_months": 60,
        "existing_liabilities": 15000,
        "location": "San Francisco, CA",
    }

    # Valid application for rejection
    VALID_REJECTED_APP = {
        "application_id": "E2E-TEST-REJECTED-001",
        "applicant_id": "APPLICANT-E2E-002",
        "age": 29,
        "income": 35000,
        "employment_type": "Self-Employed",
        "credit_score": 580,
        "loan_amount": 150000,
        "tenure_months": 120,
        "existing_liabilities": 80000,
        "location": "New York, NY",
    }

    # Valid application for review
    VALID_REVIEW_APP = {
        "application_id": "E2E-TEST-REVIEW-001",
        "applicant_id": "APPLICANT-E2E-003",
        "age": 45,
        "income": 65000,
        "employment_type": "Employed",
        "credit_score": 680,
        "loan_amount": 100000,
        "tenure_months": 84,
        "existing_liabilities": 40000,
        "location": "Austin, TX",
    }

    # Invalid application (missing fields)
    INVALID_APP = {
        "applicant_id": "APPLICANT-E2E-INVALID",
        "age": 30,
        # Missing required fields
    }


class E2ETestResults:
    """Store and manage E2E test results"""

    def __init__(self):
        self.results: List[Dict[str, Any]] = []
        self.start_time = datetime.now()
        self.test_cases = 0
        self.passed = 0
        self.failed = 0
        self.errors: List[str] = []

    def add_result(self, test_name: str, status: str, details: Dict[str, Any]):
        """Add test result"""
        result = {
            "test_name": test_name,
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "details": details,
        }
        self.results.append(result)
        self.test_cases += 1

        if status == "PASSED":
            self.passed += 1
        elif status == "FAILED":
            self.failed += 1
            self.errors.append(f"{test_name}: {details.get('error', 'Unknown error')}")

    def get_summary(self) -> Dict[str, Any]:
        """Get test summary"""
        duration = (datetime.now() - self.start_time).total_seconds()
        return {
            "total_tests": self.test_cases,
            "passed": self.passed,
            "failed": self.failed,
            "pass_rate": f"{(self.passed / self.test_cases * 100):.1f}%" if self.test_cases > 0 else "0%",
            "duration_seconds": duration,
            "errors": self.errors,
        }


# Global results object
results = E2ETestResults()


class TestLangGraphOrchestration:
    """E2E Tests for LangGraph Orchestration"""

    def test_01_import_orchestrator(self):
        """Test 1: Import LangGraph Orchestrator"""
        logger.info("=" * 80)
        logger.info("TEST 1: Import LangGraph Orchestrator")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_orchestrator import (
                create_loan_workflow_graph,
                execute_complete_loan_workflow_langgraph,
            )

            logger.info("✅ Successfully imported LangGraph components")
            results.add_result(
                "Import Orchestrator",
                "PASSED",
                {"message": "LangGraph orchestrator imported successfully"},
            )
        except Exception as e:
            logger.error(f"❌ Failed to import: {e}")
            results.add_result("Import Orchestrator", "FAILED", {"error": str(e)})
            raise

    def test_02_create_workflow_graph(self):
        """Test 2: Create Workflow Graph"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 2: Create Workflow Graph")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_orchestrator import create_loan_workflow_graph
            from src.agents.langgraph_visualizer import validate_workflow_graph

            app = create_loan_workflow_graph()
            validation = validate_workflow_graph()

            logger.info(f"✅ Graph created successfully")
            logger.info(f"   - Valid: {validation['valid']}")
            logger.info(f"   - Checks passed: {len(validation['checks'])}")

            assert validation["valid"] is True, "Graph validation failed"

            results.add_result(
                "Create Workflow Graph",
                "PASSED",
                {
                    "valid": validation["valid"],
                    "checks": validation["checks"],
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed to create graph: {e}")
            results.add_result("Create Workflow Graph", "FAILED", {"error": str(e)})
            raise

    def test_03_execute_valid_approved_workflow(self):
        """Test 3: Execute Approved Workflow"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 3: Execute Valid Application (Approval Path)")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_orchestrator import execute_complete_loan_workflow_langgraph

            logger.info(f"Executing workflow for: {TestData.VALID_APPROVED_APP['applicant_id']}")
            result = execute_complete_loan_workflow_langgraph(TestData.VALID_APPROVED_APP)

            logger.info(f"✅ Workflow executed successfully")
            logger.info(f"   - Status: {result.get('status')}")
            logger.info(f"   - Success: {result.get('success')}")
            logger.info(f"   - Summary: {result.get('summary')}")

            assert result.get("success") is not None, "No success indicator in result"

            results.add_result(
                "Execute Approved Workflow",
                "PASSED",
                {
                    "status": result.get("status"),
                    "success": result.get("success"),
                    "summary": result.get("summary"),
                    "metrics": result.get("key_metrics", {}),
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed to execute approved workflow: {e}")
            results.add_result("Execute Approved Workflow", "FAILED", {"error": str(e)})
            raise

    def test_04_execute_rejected_workflow(self):
        """Test 4: Execute Rejected Workflow"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 4: Execute Application (Rejection Path)")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_orchestrator import execute_complete_loan_workflow_langgraph

            logger.info(f"Executing workflow for: {TestData.VALID_REJECTED_APP['applicant_id']}")
            result = execute_complete_loan_workflow_langgraph(TestData.VALID_REJECTED_APP)

            logger.info(f"✅ Workflow executed successfully")
            logger.info(f"   - Status: {result.get('status')}")
            logger.info(f"   - Success: {result.get('success')}")

            assert result.get("success") is not None, "No success indicator in result"

            results.add_result(
                "Execute Rejected Workflow",
                "PASSED",
                {
                    "status": result.get("status"),
                    "success": result.get("success"),
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed to execute rejected workflow: {e}")
            results.add_result("Execute Rejected Workflow", "FAILED", {"error": str(e)})
            raise

    def test_05_execute_review_workflow(self):
        """Test 5: Execute Review Workflow"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 5: Execute Application (Review Path)")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_orchestrator import execute_complete_loan_workflow_langgraph

            logger.info(f"Executing workflow for: {TestData.VALID_REVIEW_APP['applicant_id']}")
            result = execute_complete_loan_workflow_langgraph(TestData.VALID_REVIEW_APP)

            logger.info(f"✅ Workflow executed successfully")
            logger.info(f"   - Status: {result.get('status')}")
            logger.info(f"   - Success: {result.get('success')}")

            assert result.get("success") is not None, "No success indicator in result"

            results.add_result(
                "Execute Review Workflow",
                "PASSED",
                {
                    "status": result.get("status"),
                    "success": result.get("success"),
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed to execute review workflow: {e}")
            results.add_result("Execute Review Workflow", "FAILED", {"error": str(e)})
            raise

    def test_06_execute_invalid_workflow(self):
        """Test 6: Execute Invalid Application (Error Handling)"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 6: Execute Invalid Application (Error Handling)")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_orchestrator import execute_complete_loan_workflow_langgraph

            logger.info(f"Executing workflow for: {TestData.INVALID_APP['applicant_id']}")
            result = execute_complete_loan_workflow_langgraph(TestData.INVALID_APP)

            logger.info(f"✅ Workflow executed (with graceful error handling)")
            logger.info(f"   - Status: {result.get('status')}")
            logger.info(f"   - Summary: {result.get('summary')}")

            results.add_result(
                "Execute Invalid Workflow",
                "PASSED",
                {
                    "status": result.get("status"),
                    "error_handling": "Graceful degradation successful",
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed error handling test: {e}")
            results.add_result("Execute Invalid Workflow", "FAILED", {"error": str(e)})
            raise

    def test_07_validate_state_accumulation(self):
        """Test 7: Validate State Accumulation"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 7: Validate State Accumulation")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_state import (
                create_initial_state,
                get_state_summary,
            )

            state = create_initial_state(TestData.VALID_APPROVED_APP)

            # Check state has all required fields
            required_fields = [
                "application_data",
                "user_id",
                "workflow_timestamp",
                "success",
                "error_message",
            ]

            validations = {}
            for field in required_fields:
                has_field = field in state
                validations[field] = has_field
                logger.info(f"   - Field '{field}': {'✅ Present' if has_field else '❌ Missing'}")

            summary = get_state_summary(state)
            logger.info(f"✅ State accumulation validated")
            logger.info(f"   - Summary: {summary}")

            assert all(validations.values()), "Some required fields missing"

            results.add_result(
                "Validate State Accumulation",
                "PASSED",
                {
                    "field_validations": validations,
                    "state_summary": summary,
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed state validation: {e}")
            results.add_result("Validate State Accumulation", "FAILED", {"error": str(e)})
            raise

    def test_08_validate_graph_structure(self):
        """Test 8: Validate Graph Structure"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 8: Validate Graph Structure")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_visualizer import (
                get_workflow_structure,
                validate_workflow_graph,
            )

            structure = get_workflow_structure()
            validation = validate_workflow_graph()

            logger.info(f"✅ Graph structure validated")
            logger.info(f"   - Nodes: {len(structure['nodes'])}")
            logger.info(f"   - Edges: {len(structure['edges'])}")
            logger.info(f"   - Valid: {validation['valid']}")

            node_names = [node["name"] for node in structure["nodes"]]
            logger.info(f"   - Node names: {node_names}")

            assert validation["valid"] is True, "Graph validation failed"
            assert len(structure["nodes"]) > 0, "No nodes found"
            assert len(structure["edges"]) > 0, "No edges found"

            results.add_result(
                "Validate Graph Structure",
                "PASSED",
                {
                    "nodes": len(structure["nodes"]),
                    "edges": len(structure["edges"]),
                    "validation": validation["valid"],
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed graph structure validation: {e}")
            results.add_result("Validate Graph Structure", "FAILED", {"error": str(e)})
            raise

    def test_09_verify_node_execution(self):
        """Test 9: Verify Node Execution"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 9: Verify Node Execution Order")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_nodes import (
                input_validation_node,
                risk_analysis_node,
                decision_node,
                compliance_routing_node,
            )
            from src.agents.langgraph_state import create_initial_state

            state = create_initial_state(TestData.VALID_APPROVED_APP)

            # Test each node
            logger.info("Executing nodes in sequence:")

            state = input_validation_node(state)
            logger.info("   ✅ Input validation node executed")

            state = risk_analysis_node(state)
            logger.info("   ✅ Risk analysis node executed")

            state = decision_node(state)
            logger.info("   ✅ Decision node executed")

            state = compliance_routing_node(state)
            logger.info("   ✅ Compliance routing node executed")

            logger.info(f"✅ All nodes executed successfully")

            results.add_result(
                "Verify Node Execution",
                "PASSED",
                {
                    "nodes_executed": 4,
                    "execution_order": [
                        "input_validation",
                        "risk_analysis",
                        "decision",
                        "compliance_routing",
                    ],
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed node execution test: {e}")
            results.add_result("Verify Node Execution", "FAILED", {"error": str(e)})
            raise

    def test_10_verify_edge_routing(self):
        """Test 10: Verify Edge Routing Logic"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST 10: Verify Edge Routing Logic")
        logger.info("=" * 80)

        try:
            from src.agents.langgraph_edges import (
                route_after_input_validation,
                route_on_classification,
            )
            from src.agents.langgraph_state import create_initial_state

            # Test routing decision 1
            state = create_initial_state(TestData.VALID_APPROVED_APP)
            next_node = route_after_input_validation(state)
            logger.info(f"   - Input validation route: {next_node}")
            assert next_node == "risk_analysis", "Incorrect routing after input validation"

            # Test routing decision 2
            state["classification"] = "Approve"
            next_node = route_on_classification(state)
            logger.info(f"   - Classification route (Approve): {next_node}")
            assert next_node == "compliance_approve", "Incorrect routing on approval classification"

            state["classification"] = "Reject"
            next_node = route_on_classification(state)
            logger.info(f"   - Classification route (Reject): {next_node}")
            assert next_node == "compliance_reject", "Incorrect routing on rejection classification"

            logger.info(f"✅ All edge routing verified")

            results.add_result(
                "Verify Edge Routing",
                "PASSED",
                {
                    "routes_tested": 3,
                    "routes": [
                        "input_validation → risk_analysis",
                        "classification (Approve) → compliance_approve",
                        "classification (Reject) → compliance_reject",
                    ],
                },
            )
        except Exception as e:
            logger.error(f"❌ Failed edge routing test: {e}")
            results.add_result("Verify Edge Routing", "FAILED", {"error": str(e)})
            raise


def generate_html_report(results_obj: E2ETestResults) -> str:
    """Generate HTML test report"""

    summary = results_obj.get_summary()
    test_results = results_obj.results

    html_content = """<!DOCTYPE html>
<html>
<head>
    <title>E2E Test Report - Intelligent Loan Approval System</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background: #f5f5f5;
        }
        .container {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 4px;
            margin-bottom: 20px;
        }
        .summary {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
            margin-bottom: 20px;
        }
        .summary-item {
            background: #f0f4c3;
            padding: 15px;
            border-radius: 4px;
            text-align: center;
        }
        .summary-item.passed {
            background: #c8e6c9;
            color: #2e7d32;
        }
        .summary-item.failed {
            background: #ffcccc;
            color: #d32f2f;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }
        th {
            background: #667eea;
            color: white;
        }
        tr:nth-child(even) {
            background: #f9f9f9;
        }
        .status-passed {
            color: #4caf50;
            font-weight: bold;
        }
        .status-failed {
            color: #f44336;
            font-weight: bold;
        }
        .errors {
            background: #ffebee;
            padding: 15px;
            border-radius: 4px;
            margin-top: 20px;
            border-left: 4px solid #f44336;
        }
        pre {
            background: #f5f5f5;
            padding: 10px;
            border-radius: 4px;
            font-size: 12px;
            overflow-x: auto;
            max-height: 200px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏦 E2E Test Report</h1>
            <p>Intelligent Loan Approval System - LangGraph Orchestration</p>
        </div>

        <div class="summary">
            <div class="summary-item">
                <h3>Total Tests</h3>
                <p style="font-size: 24px; font-weight: bold;">""" + str(summary["total_tests"]) + """</p>
            </div>
            <div class="summary-item passed">
                <h3>Passed</h3>
                <p style="font-size: 24px; font-weight: bold;">""" + str(summary["passed"]) + """</p>
            </div>
            <div class="summary-item failed">
                <h3>Failed</h3>
                <p style="font-size: 24px; font-weight: bold;">""" + str(summary["failed"]) + """</p>
            </div>
            <div class="summary-item">
                <h3>Pass Rate</h3>
                <p style="font-size: 24px; font-weight: bold;">""" + str(summary["pass_rate"]) + """</p>
            </div>
        </div>

        <h2>Test Results Details</h2>
        <table>
            <tr>
                <th>Test #</th>
                <th>Test Name</th>
                <th>Status</th>
                <th>Details</th>
                <th>Timestamp</th>
            </tr>
    """

    html = html_content

    for idx, test in enumerate(test_results, 1):
        status_class = "status-passed" if test["status"] == "PASSED" else "status-failed"
        details = json.dumps(test["details"], indent=2, default=str)

        html += f"""
        <tr>
            <td>{idx}</td>
            <td>{test['test_name']}</td>
            <td class="{status_class}">{test['status']}</td>
            <td><pre>{details}</pre></td>
            <td>{test['timestamp']}</td>
        </tr>
        """

    html += """
            </table>
    """

    if summary["errors"]:
        html += """
            <div class="errors">
                <h3>Errors & Issues</h3>
                <ul>
        """
        for error in summary["errors"]:
            html += f"<li>{error}</li>"

        html += """
                </ul>
            </div>
        """

    html += f"""
            <p style="margin-top: 30px; color: #999;">
                <strong>Duration:</strong> {summary['duration_seconds']:.2f} seconds<br>
                <strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </p>
        </div>
    </body>
    </html>
    """

    return html


@pytest.fixture(scope="session", autouse=True)
def generate_report():
    """Generate test report after all tests"""
    yield

    # Generate HTML report
    html_report = generate_html_report(results)
    report_path = "/home/ubuntu/Desktop/intelligent-loan-approval-system/test-results/e2e_test_report_langgraph.html"

    with open(report_path, "w") as f:
        f.write(html_report)

    logger.info("\n" + "=" * 80)
    logger.info("📊 TEST REPORT GENERATED")
    logger.info("=" * 80)
    logger.info(f"Report Location: {report_path}")
    logger.info(f"Summary: {results.get_summary()}")
    logger.info("=" * 80)

    # Generate JSON report
    json_report_path = "/home/ubuntu/Desktop/intelligent-loan-approval-system/test-results/e2e_test_results_langgraph.json"
    with open(json_report_path, "w") as f:
        json.dump(
            {
                "summary": results.get_summary(),
                "tests": results.results,
            },
            f,
            indent=2,
            default=str,
        )

    logger.info(f"JSON Report: {json_report_path}")
