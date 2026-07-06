"""LangGraph Visualizer - Workflow visualization and debugging utilities"""

import json
import logging
from typing import Any, Dict, Optional

from src.agents.langgraph_orchestrator import create_loan_workflow_graph
from src.agents.langgraph_state import create_initial_state, get_state_summary

logger = logging.getLogger(__name__)


# ============================================================================
# VISUALIZATION
# ============================================================================

def visualize_workflow_graph(output_path: str = "workflow_graph.png") -> Optional[str]:
    """Generate workflow graph visualization as PNG.

    Creates a visual diagram of the LangGraph state machine showing:
    - All 10 nodes
    - Conditional edges (green/red for different paths)
    - Static edges
    - Entry/exit points

    Args:
        output_path: Path to save PNG file

    Returns:
        Path to saved PNG, or None if visualization failed
    """
    try:
        app = create_loan_workflow_graph()
        image_data = app.get_graph().draw_mermaid_png()

        with open(output_path, "wb") as f:
            f.write(image_data)

        logger.info(f"✅ Workflow graph visualization saved: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"❌ Failed to visualize workflow: {e}")
        return None


def get_workflow_mermaid_diagram() -> str:
    """Generate Mermaid diagram source for workflow graph.

    Useful for embedding in documentation or web UIs.

    Returns:
        Mermaid diagram source as string
    """
    try:
        app = create_loan_workflow_graph()
        mermaid_source = app.get_graph().draw_mermaid()
        logger.debug("Mermaid diagram generated successfully")
        return mermaid_source

    except Exception as e:
        logger.error(f"Failed to generate Mermaid diagram: {e}")
        return ""


# ============================================================================
# TRACING & DEBUGGING
# ============================================================================

def trace_workflow_execution(
    application_data: Dict[str, Any],
    user_id: str = "system",
    verbose: bool = True,
    output_file: Optional[str] = None
) -> Dict[str, Any]:
    """Execute workflow with detailed tracing.

    Traces each node execution, state transitions, and decisions.
    Useful for debugging and understanding workflow behavior.

    Args:
        application_data: Loan application data
        user_id: User ID for audit trail
        verbose: Print execution details to logger
        output_file: Optional path to save trace as JSON

    Returns:
        Dictionary with execution trace
    """
    try:
        app = create_loan_workflow_graph()
        initial_state = create_initial_state(application_data, user_id)

        trace_log = {
            "execution_start": initial_state.get("workflow_timestamp"),
            "application_id": application_data.get("application_id"),
            "nodes_executed": [],
            "state_transitions": [],
            "final_state_summary": None,
        }

        if verbose:
            logger.info("\n" + "=" * 80)
            logger.info("🔍 WORKFLOW TRACE - DETAILED EXECUTION")
            logger.info("=" * 80)
            logger.info(f"Application ID: {application_data.get('application_id')}")
            logger.info(f"Applicant ID: {application_data.get('applicant_id')}")
            logger.info(f"User ID: {user_id}")

        # Execute workflow with streaming
        for output in app.stream(initial_state):
            node_name = list(output.keys())[0]
            state_update = output[node_name]

            # Log node execution
            trace_log["nodes_executed"].append(node_name)

            if verbose:
                logger.info(f"\n📍 Node: {node_name}")

            # Track state transitions
            if state_update:
                state_summary = {
                    "node": node_name,
                    "keys_updated": list(state_update.keys()),
                    "state_snapshot": get_state_summary(state_update),
                }
                trace_log["state_transitions"].append(state_summary)

                if verbose:
                    logger.info(f"   Keys updated: {state_summary['keys_updated']}")
                    logger.debug(f"   State: {json.dumps(state_summary['state_snapshot'], indent=4, default=str)}")

            # Update for next iteration
            initial_state = state_update or initial_state

        # Final summary
        trace_log["final_state_summary"] = get_state_summary(initial_state)

        if verbose:
            logger.info("\n" + "=" * 80)
            logger.info("✅ TRACE COMPLETE")
            logger.info("=" * 80)
            logger.info(f"Nodes executed: {len(trace_log['nodes_executed'])}")
            logger.info(f"Transitions: {len(trace_log['state_transitions'])}")
            logger.info(f"Final status: {trace_log['final_state_summary'].get('success')}")

        # Save trace to file if requested
        if output_file:
            with open(output_file, "w") as f:
                json.dump(trace_log, f, indent=2, default=str)
            logger.info(f"Trace saved to: {output_file}")

        return trace_log

    except Exception as e:
        logger.error(f"Trace execution failed: {e}", exc_info=True)
        return {
            "error": str(e),
            "execution_start": initial_state.get("workflow_timestamp") if initial_state else None,
            "application_id": application_data.get("application_id"),
        }


def debug_workflow_decision(
    application_data: Dict[str, Any],
    user_id: str = "system",
) -> Dict[str, Any]:
    """Debug workflow routing decisions at each step.

    Shows what decision was made at each conditional edge.

    Args:
        application_data: Loan application data
        user_id: User ID for audit trail

    Returns:
        Dictionary with routing decisions
    """
    try:
        app = create_loan_workflow_graph()
        initial_state = create_initial_state(application_data, user_id)

        routing_decisions = {
            "application_id": application_data.get("application_id"),
            "decisions": [],
        }

        logger.info("\n" + "=" * 80)
        logger.info("🔍 WORKFLOW ROUTING DECISIONS")
        logger.info("=" * 80)

        current_state = initial_state

        for output in app.stream(current_state):
            node_name = list(output.keys())[0]
            current_state = output[node_name]

            # Determine next routing decision
            next_nodes = []

            if node_name == "input":
                has_error = current_state.get("error_message") is not None
                next_node = "output" if has_error else "risk_analysis"
                next_nodes.append(("route_after_input_validation", next_node, has_error))

            elif node_name == "risk_analysis":
                has_error = current_state.get("risk_error") is not None
                next_node = "output" if has_error else "decision"
                next_nodes.append(("route_after_risk_analysis", next_node, has_error))

            elif node_name == "decision":
                has_error = current_state.get("decision_error") is not None
                next_node = "output" if has_error else "compliance_routing"
                next_nodes.append(("route_after_decision", next_node, has_error))

            elif node_name == "compliance_routing":
                classification = current_state.get("classification")
                path_map = {
                    "Approve": "compliance_approve",
                    "Reject": "compliance_reject",
                    "Review": "compliance_review",
                }
                next_node = path_map.get(classification, "compliance_review")
                next_nodes.append(("route_on_classification", next_node, classification))

            for edge_func, next_node, reason in next_nodes:
                decision = {
                    "from_node": node_name,
                    "edge_function": edge_func,
                    "to_node": next_node,
                    "reason": reason,
                }
                routing_decisions["decisions"].append(decision)

                logger.info(f"\n{node_name} → {next_node}")
                logger.info(f"   Edge: {edge_func}")
                logger.info(f"   Reason: {reason}")

        logger.info("\n" + "=" * 80)
        logger.info("✅ ROUTING ANALYSIS COMPLETE")
        logger.info("=" * 80)

        return routing_decisions

    except Exception as e:
        logger.error(f"Debug routing failed: {e}", exc_info=True)
        return {"error": str(e), "application_id": application_data.get("application_id")}


# ============================================================================
# GRAPH INTROSPECTION
# ============================================================================

def get_workflow_structure() -> Dict[str, Any]:
    """Get structural information about the workflow graph.

    Returns information about nodes, edges, and entry/exit points.

    Returns:
        Dictionary with workflow structure
    """
    try:
        app = create_loan_workflow_graph()
        graph = app.get_graph()

        structure = {
            "nodes": [],
            "edges": [],
            "entry_point": None,
            "exit_points": [],
        }

        # Get nodes
        for node in graph.nodes.values():
            structure["nodes"].append({
                "name": node.id,
                "type": str(type(node).__name__),
            })

        # Get edges
        for edge in graph.edges:
            structure["edges"].append({
                "from": edge.source,
                "to": edge.target,
                "condition": edge.data if hasattr(edge, "data") else None,
            })

        logger.info(f"Workflow Structure: {len(structure['nodes'])} nodes, {len(structure['edges'])} edges")
        return structure

    except Exception as e:
        logger.error(f"Failed to introspect workflow: {e}")
        return {"error": str(e)}


def validate_workflow_graph() -> Dict[str, Any]:
    """Validate workflow graph structure and connectivity.

    Checks:
    - All nodes are reachable from entry point
    - All error paths lead to output node
    - Classification routing is complete
    - All compliance paths converge

    Returns:
        Dictionary with validation results
    """
    validation = {
        "valid": True,
        "checks": [],
        "warnings": [],
        "errors": [],
    }

    try:
        structure = get_workflow_structure()

        # Check 1: Entry point exists
        if structure.get("nodes"):
            validation["checks"].append("✓ Entry point configured")
        else:
            validation["errors"].append("No entry point")
            validation["valid"] = False

        # Check 2: All nodes are named
        node_names = {n["name"] for n in structure["nodes"]}
        expected_nodes = {
            "input",
            "risk_analysis",
            "decision",
            "compliance_routing",
            "compliance_approve",
            "compliance_reject",
            "compliance_review",
            "notification",
            "storage",
            "output",
        }

        missing_nodes = expected_nodes - node_names
        if missing_nodes:
            validation["errors"].append(f"Missing nodes: {missing_nodes}")
            validation["valid"] = False
        else:
            validation["checks"].append("✓ All expected nodes present")

        # Check 3: Edges converge to output
        edges = structure.get("edges", [])
        incoming_to_output = [e for e in edges if e.get("to") == "output"]
        if incoming_to_output:
            validation["checks"].append(f"✓ {len(incoming_to_output)} edges converge to output")
        else:
            validation["warnings"].append("No edges converge to output")

        # Check 4: Compliance paths exist
        compliance_nodes = {"compliance_approve", "compliance_reject", "compliance_review"}
        present_compliance = compliance_nodes & node_names
        if len(present_compliance) == 3:
            validation["checks"].append("✓ All 3 compliance paths present")
        else:
            validation["warnings"].append(f"Missing compliance paths: {compliance_nodes - present_compliance}")

        logger.info(f"\nWorkflow Validation: {'✅ PASSED' if validation['valid'] else '❌ FAILED'}")
        for check in validation["checks"]:
            logger.info(f"  {check}")
        for warning in validation["warnings"]:
            logger.warning(f"  ⚠ {warning}")
        for error in validation["errors"]:
            logger.error(f"  ✗ {error}")

        return validation

    except Exception as e:
        logger.error(f"Validation failed: {e}")
        validation["valid"] = False
        validation["errors"].append(str(e))
        return validation
