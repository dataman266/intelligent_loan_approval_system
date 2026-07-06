"""Decision Synthesis MCP Client - Decision operations via MCP"""

import json
import logging
from typing import Dict, Any, Optional, List

from .mcp_server_manager import MCPServerManager, get_mcp_manager

logger = logging.getLogger(__name__)


class DecisionSynthesisMCPClient:
    """Client for Decision Synthesis MCP server."""

    def __init__(self, manager: Optional[MCPServerManager] = None):
        """Initialize Decision Synthesis MCP client.

        Args:
            manager: MCPServerManager instance (uses global if None)
        """
        self.manager = manager or get_mcp_manager()
        self.server_name = "decision-synthesis-mcp"

    def get_decision_thresholds(self) -> Dict[str, Any]:
        """Get all decision threshold configurations.

        Returns:
            Dictionary with decision threshold configurations
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_decision_thresholds", {})
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting decision thresholds: {e}")
            return self._default_thresholds()

    def get_loan_policies(self) -> Dict[str, Any]:
        """Get applicable loan policies and decision criteria.

        Returns:
            Dictionary with loan policies
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_loan_policies", {})
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting loan policies: {e}")
            return self._default_policies()

    def get_historical_decisions(
        self,
        classification: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        min_confidence: Optional[float] = None,
        max_confidence: Optional[float] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Query historical decision data with filters.

        Args:
            classification: Filter by Approve/Reject/Review
            date_from: Start date for filtering
            date_to: End date for filtering
            min_confidence: Minimum confidence level (0-100)
            max_confidence: Maximum confidence level (0-100)
            limit: Number of records
            offset: Pagination offset

        Returns:
            Dictionary with historical decisions and statistics
        """
        try:
            args = {
                "limit": limit,
                "offset": offset
            }
            if classification:
                args["classification"] = classification
            if date_from:
                args["date_from"] = date_from
            if date_to:
                args["date_to"] = date_to
            if min_confidence is not None:
                args["min_confidence"] = min_confidence
            if max_confidence is not None:
                args["max_confidence"] = max_confidence

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_historical_decisions", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting historical decisions: {e}")
            return {"error": str(e), "records": []}

    def store_loan_decision(
        self,
        application_id: str,
        classification: str,
        risk_score: float,
        confidence_level: float,
        key_factors: str,
        explanation: str,
        decision_rationale: str,
        approval_score: Optional[float] = None
    ) -> Dict[str, Any]:
        """Store a loan decision in the database with audit trail.

        Args:
            application_id: Unique application identifier
            classification: Approve/Reject/Review
            risk_score: Risk score (0-100)
            confidence_level: Confidence level (0-100)
            key_factors: JSON string of key decision factors
            explanation: Natural language explanation
            decision_rationale: JSON string of decision rationale
            approval_score: Approval score (0-1)

        Returns:
            Response from MCP server
        """
        try:
            args = {
                "application_id": application_id,
                "classification": classification,
                "risk_score": risk_score,
                "confidence_level": confidence_level,
                "key_factors": key_factors,
                "explanation": explanation,
                "decision_rationale": decision_rationale,
            }
            if approval_score is not None:
                args["approval_score"] = approval_score

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("store_loan_decision", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error storing loan decision: {e}")
            return {"success": False, "error": str(e)}

    def get_loan_decision(self, application_id: str) -> Dict[str, Any]:
        """Retrieve a stored loan decision by application ID.

        Args:
            application_id: Application ID to retrieve

        Returns:
            Stored loan decision data
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_loan_decision", {
                "application_id": application_id
            })
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting loan decision: {e}")
            return {"success": False, "error": str(e)}

    def audit_decision(self, application_id: str) -> Dict[str, Any]:
        """Get full audit trail for a loan decision.

        Args:
            application_id: Application ID to audit

        Returns:
            Audit trail data
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("audit_decision", {
                "application_id": application_id
            })
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error auditing decision: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def _default_thresholds() -> Dict[str, Any]:
        """Return default decision thresholds as fallback."""
        return {
            "approval_score": {
                "approve_threshold": 0.40,
                "reject_threshold": 0.65,
                "review_range_min": 0.40,
                "review_range_max": 0.65
            },
            "confidence": {
                "min_confidence_approve": 75,
                "min_confidence_reject": 60,
                "min_confidence_review": 50
            },
            "dti_thresholds": {
                "low_max": 0.36,
                "medium_max": 0.50,
                "high_max": 0.70
            },
            "credit_score_thresholds": {
                "excellent": 750,
                "good": 700,
                "fair": 650,
                "poor": 600,
                "very_poor": 0
            },
            "loan_to_income_thresholds": {
                "low_max": 3.0,
                "medium_max": 5.0,
                "high_max": 8.0
            },
            "age_thresholds": {
                "min_age": 18,
                "optimal_min": 25,
                "optimal_max": 55,
                "max_age": 75
            },
            "scoring_weights": {
                "dti_risk_weight": 0.30,
                "credit_risk_weight": 0.35,
                "loan_risk_weight": 0.25,
                "income_stability_weight": 0.10
            }
        }

    @staticmethod
    def _default_policies() -> Dict[str, Any]:
        """Return default policies as fallback."""
        return {
            "policies": [
                {
                    "policy_id": "POL-001",
                    "name": "Primary Approval Policy",
                    "description": "Main policy for loan approvals",
                    "conditions": {
                        "approval_score": "< 0.40",
                        "confidence_level": "> 75%",
                        "anomalies": "No critical anomalies"
                    }
                },
                {
                    "policy_id": "POL-002",
                    "name": "Rejection Policy",
                    "description": "Policy for loan rejections",
                    "conditions": {
                        "approval_score": ">= 0.65",
                        "confidence_level": "> 60%",
                        "risk_level": "Very High"
                    }
                },
                {
                    "policy_id": "POL-003",
                    "name": "Manual Review Policy",
                    "description": "Policy for cases requiring manual review",
                    "conditions": {
                        "approval_score": "0.40-0.65 OR",
                        "confidence_level": "< 60%",
                        "conflicting_signals": "Present"
                    }
                }
            ],
            "appeal_process": {
                "allowed": True,
                "max_appeals": 2,
                "review_period_days": 30
            }
        }
