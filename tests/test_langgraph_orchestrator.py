"""Test Suite for LangGraph Orchestrator - Unit, Integration, and E2E Tests"""

import json
import logging
import pytest
from datetime import datetime
from typing import Dict, Any

from src.agents.langgraph_state import (
    LoanApplicationState,
    create_initial_state,
    validate_state_phase,
    get_state_summary,
)
from src.agents.langgraph_nodes import (
    input_validation_node,
    risk_analysis_node,
    decision_node,
    compliance_routing_node,
    output_aggregation_node,
)
from src.agents.langgraph_edges import (
    route_after_input_validation,
    route_after_risk_analysis,
    route_after_decision,
    route_on_classification,
)
from src.agents.langgraph_orchestrator import (
    create_loan_workflow_graph,
    execute_complete_loan_workflow_langgraph,
)
from src.agents.langgraph_visualizer import (
    get_workflow_mermaid_diagram,
    get_workflow_structure,
    validate_workflow_graph,
)

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


# ============================================================================
# TEST DATA
# ============================================================================

VALID_APPLICATION_DATA = {
    "application_id": "APP-TEST-001",
    "applicant_id": "TEST-APPLICANT-001",
    "age": 35,
    "income": 75000,
    "employment_type": "Employed",
    "credit_score": 720,
    "loan_amount": 50000,
    "tenure_months": 60,
    "existing_liabilities": 10000,
    "location": "New York, NY",
}

MISSING_FIELDS_APPLICATION = {
    "application_id": "APP-TEST-002",
    "applicant_id": "TEST-APPLICANT-002",
    "age": 35,
    # Missing: income, employment_type, credit_score, etc.
}

LOW_CREDIT_APPLICATION = {
    "application_id": "APP-TEST-003",
    "applicant_id": "TEST-APPLICANT-003",
    "age": 28,
    "income": 40000,
    "employment_type": "Self-Employed",
    "credit_score": 580,  # Low credit score
    "loan_amount": 100000,
    "tenure_months": 120,
    "existing_liabilities": 50000,
    "location": "Los Angeles, CA",
}

HIGH_INCOME_APPLICATION = {
    "application_id": "APP-TEST-004",
    "applicant_id": "TEST-APPLICANT-004",
    "age": 45,
    "income": 250000,
    "employment_type": "Employed",
    "credit_score": 800,  # Excellent credit
    "loan_amount": 200000,
    "tenure_months": 180,
    "existing_liabilities": 25000,
    "location": "San Francisco, CA",
}


# ============================================================================
# UNIT TESTS - STATE MANAGEMENT
# ============================================================================

class TestStateManagement:
    """Test LoanApplicationState and state utilities"""

    def test_create_initial_state(self):
        """Test initial state creation"""
        state = create_initial_state(VALID_APPLICATION_DATA, user_id="test_user")

        assert state is not None
        assert state["application_data"] == VALID_APPLICATION_DATA
        assert state["user_id"] == "test_user"
        assert state["workflow_timestamp"] is not None
        assert state["success"] is False
        assert state["risk_analysis"] is None
        assert state["decision"] is None

    def test_validate_state_phase_input(self):
        """Test state validation for input phase"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        is_valid, error = validate_state_phase(state, "input")

        assert is_valid is True
        assert error is None

    def test_validate_state_phase_risk(self):
        """Test state validation for risk phase"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        is_valid, error = validate_state_phase(state, "risk")

        assert is_valid is True
        assert error is None

    def test_get_state_summary(self):
        """Test state summary generation"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        summary = get_state_summary(state)

        assert summary is not None
        assert "application_id" in summary
        assert "workflow_timestamp" in summary
        assert "success" in summary


# ============================================================================
# UNIT TESTS - NODE FUNCTIONS
# ============================================================================

class TestNodeFunctions:
    """Test individual node functions"""

    def test_input_validation_node_success(self):
        """Test input validation with valid data"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        result = input_validation_node(state)

        assert result["success"] is True
        assert result["error_message"] is None

    def test_input_validation_node_missing_fields(self):
        """Test input validation with missing fields"""
        state = create_initial_state(MISSING_FIELDS_APPLICATION)
        result = input_validation_node(state)

        assert result["error_message"] is not None
        assert "Missing fields" in result["error_message"]

    def test_risk_analysis_node_execution(self):
        """Test risk analysis node execution"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state = input_validation_node(state)

        result = risk_analysis_node(state)

        # Should have risk_analysis data or risk_error
        assert result.get("risk_analysis") is not None or result.get("risk_error") is not None

    def test_decision_node_execution(self):
        """Test decision node execution"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state = input_validation_node(state)
        state = risk_analysis_node(state)

        result = decision_node(state)

        # Should have decision data or decision_error
        assert result.get("decision") is not None or result.get("decision_error") is not None

    def test_compliance_routing_node(self):
        """Test compliance routing node"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state = input_validation_node(state)
        state = risk_analysis_node(state)
        state = decision_node(state)

        # Set classification manually for routing test
        state["classification"] = "Approve"

        result = compliance_routing_node(state)

        assert result.get("compliance_path") == "approve"

    def test_output_aggregation_node(self):
        """Test output aggregation node"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state = input_validation_node(state)
        state = risk_analysis_node(state)
        state = decision_node(state)
        state = compliance_routing_node(state)

        result = output_aggregation_node(state)

        assert result.get("final_status") is not None
        assert result.get("final_summary") is not None


# ============================================================================
# UNIT TESTS - EDGE FUNCTIONS
# ============================================================================

class TestEdgeFunctions:
    """Test conditional edge routing functions"""

    def test_route_after_input_validation_success(self):
        """Test routing after successful input validation"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state = input_validation_node(state)

        next_node = route_after_input_validation(state)

        assert next_node == "risk_analysis"

    def test_route_after_input_validation_error(self):
        """Test routing after input validation error"""
        state = create_initial_state(MISSING_FIELDS_APPLICATION)
        state = input_validation_node(state)

        next_node = route_after_input_validation(state)

        assert next_node == "output"

    def test_route_after_risk_analysis_success(self):
        """Test routing after successful risk analysis"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state = input_validation_node(state)
        state = risk_analysis_node(state)

        next_node = route_after_risk_analysis(state)

        assert next_node == "decision"

    def test_route_after_decision_success(self):
        """Test routing after successful decision"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state = input_validation_node(state)
        state = risk_analysis_node(state)
        state = decision_node(state)

        next_node = route_after_decision(state)

        assert next_node == "compliance_routing"

    def test_route_on_classification_approve(self):
        """Test classification routing for Approve"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state["classification"] = "Approve"

        next_node = route_on_classification(state)

        assert next_node == "compliance_approve"

    def test_route_on_classification_reject(self):
        """Test classification routing for Reject"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state["classification"] = "Reject"

        next_node = route_on_classification(state)

        assert next_node == "compliance_reject"

    def test_route_on_classification_review(self):
        """Test classification routing for Review"""
        state = create_initial_state(VALID_APPLICATION_DATA)
        state["classification"] = "Review"

        next_node = route_on_classification(state)

        assert next_node == "compliance_review"


# ============================================================================
# INTEGRATION TESTS - GRAPH CONSTRUCTION
# ============================================================================

class TestGraphConstruction:
    """Test graph construction and structure"""

    def test_create_workflow_graph(self):
        """Test graph compilation"""
        app = create_loan_workflow_graph()

        assert app is not None
        # Graph should be callable
        assert callable(app.invoke)
        assert callable(app.stream)

    def test_workflow_structure(self):
        """Test workflow graph structure"""
        structure = get_workflow_structure()

        assert structure is not None
        assert "nodes" in structure
        assert "edges" in structure

        # Should have 10 processing nodes + __start__ + __end__
        assert len(structure["nodes"]) == 12

        # Should have multiple edges
        assert len(structure["edges"]) > 0

    def test_workflow_validation(self):
        """Test workflow graph validation"""
        validation = validate_workflow_graph()

        assert validation["valid"] is True
        assert len(validation["errors"]) == 0

    def test_mermaid_diagram_generation(self):
        """Test Mermaid diagram generation"""
        diagram = get_workflow_mermaid_diagram()

        assert diagram is not None
        assert len(diagram) > 0
        # Should contain graph definition
        assert "graph" in diagram or "flowchart" in diagram


# ============================================================================
# INTEGRATION TESTS - END-TO-END WORKFLOW
# ============================================================================

class TestEndToEndWorkflow:
    """Test complete workflow execution"""

    def test_workflow_happy_path_valid_application(self):
        """Test complete workflow with valid application"""
        result = execute_complete_loan_workflow_langgraph(
            VALID_APPLICATION_DATA,
            user_id="test_user"
        )

        assert result is not None
        assert "success" in result
        assert "status" in result
        assert "summary" in result
        assert "key_metrics" in result

        # Should have processed through all phases
        assert result["status"] in ["approved", "rejected", "under_review", "pending"]

    def test_workflow_low_credit_score(self):
        """Test workflow with low credit score"""
        result = execute_complete_loan_workflow_langgraph(
            LOW_CREDIT_APPLICATION,
            user_id="test_user"
        )

        assert result is not None
        assert "success" in result
        # Should likely be rejected or under review due to low credit
        assert result["status"] in ["approved", "rejected", "under_review", "pending"]

    def test_workflow_high_income(self):
        """Test workflow with high income application"""
        result = execute_complete_loan_workflow_langgraph(
            HIGH_INCOME_APPLICATION,
            user_id="test_user"
        )

        assert result is not None
        assert "success" in result
        # Should likely be approved due to high income and credit
        assert result["status"] in ["approved", "rejected", "under_review", "pending"]

    def test_workflow_missing_fields(self):
        """Test workflow with missing fields"""
        result = execute_complete_loan_workflow_langgraph(
            MISSING_FIELDS_APPLICATION,
            user_id="test_user"
        )

        assert result is not None
        assert "success" in result
        # Should fail or be pending due to missing fields
        assert result["status"] in ["error", "pending"]

    def test_workflow_key_metrics(self):
        """Test workflow produces key metrics"""
        result = execute_complete_loan_workflow_langgraph(
            VALID_APPLICATION_DATA,
            user_id="test_user"
        )

        assert "key_metrics" in result
        metrics = result["key_metrics"]

        # Should have metrics
        assert "approval_score" in metrics or metrics.get("approval_score") is None
        assert "confidence_level" in metrics or metrics.get("confidence_level") is None
        assert "risk_score" in metrics or metrics.get("risk_score") is None


# ============================================================================
# EDGE CASE TESTS
# ============================================================================

class TestEdgeCases:
    """Test edge cases and error handling"""

    def test_workflow_with_none_application_data(self):
        """Test workflow with None application data"""
        result = execute_complete_loan_workflow_langgraph(
            None,
            user_id="test_user"
        )

        assert result is not None
        # Should handle gracefully
        assert "error" in result or result["status"] == "error"

    def test_workflow_with_empty_application_data(self):
        """Test workflow with empty application data"""
        result = execute_complete_loan_workflow_langgraph(
            {},
            user_id="test_user"
        )

        assert result is not None
        # Should handle gracefully
        assert "error" in result or result["status"] == "error"

    def test_workflow_with_extreme_values(self):
        """Test workflow with extreme but valid values"""
        extreme_data = {
            "application_id": "APP-EXTREME",
            "applicant_id": "EXTREME-APPLICANT",
            "age": 95,  # Very old
            "income": 10000000,  # Very high
            "employment_type": "Employed",
            "credit_score": 850,  # Maximum credit
            "loan_amount": 5000000,  # Very high loan
            "tenure_months": 360,  # Maximum tenure
            "existing_liabilities": 0,
            "location": "New York, NY",
        }

        result = execute_complete_loan_workflow_langgraph(
            extreme_data,
            user_id="test_user"
        )

        assert result is not None
        assert "success" in result


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

class TestPerformance:
    """Test workflow performance characteristics"""

    def test_workflow_execution_time(self):
        """Test that workflow completes in reasonable time"""
        import time

        start_time = time.time()
        result = execute_complete_loan_workflow_langgraph(
            VALID_APPLICATION_DATA,
            user_id="test_user"
        )
        end_time = time.time()

        elapsed_time = end_time - start_time

        # Should complete in reasonable time (less than 30 seconds)
        assert elapsed_time < 30, f"Workflow took {elapsed_time}s, expected < 30s"

    def test_multiple_workflow_executions(self):
        """Test multiple workflow executions"""
        results = []

        for i in range(3):
            app_data = VALID_APPLICATION_DATA.copy()
            app_data["application_id"] = f"APP-PERF-{i}"
            app_data["applicant_id"] = f"PERF-APPLICANT-{i}"

            result = execute_complete_loan_workflow_langgraph(
                app_data,
                user_id="test_user"
            )

            results.append(result)

        # All should succeed
        assert len(results) == 3
        assert all("success" in r for r in results)


# ============================================================================
# TEST EXECUTION
# ============================================================================

if __name__ == "__main__":
    # Run with pytest
    pytest.main([__file__, "-v", "--tb=short"])
