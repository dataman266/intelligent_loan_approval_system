"""Risk Rules MCP Client - Risk assessment operations via MCP"""

import json
import logging
from typing import Dict, Any, Optional, List

from .mcp_server_manager import MCPServerManager, get_mcp_manager

logger = logging.getLogger(__name__)


class RiskRulesMCPClient:
    """Client for Risk Rules DB MCP server."""

    def __init__(self, manager: Optional[MCPServerManager] = None):
        """Initialize Risk Rules MCP client.

        Args:
            manager: MCPServerManager instance (uses global if None)
        """
        self.manager = manager or get_mcp_manager()
        self.server_name = "risk-rules-db-mcp"

    def get_risk_thresholds(self) -> Dict[str, Any]:
        """Get risk assessment threshold configurations.

        Returns:
            Dictionary with threshold configurations
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_risk_thresholds", {})
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting risk thresholds: {e}")
            # Return hardcoded defaults as fallback
            return self._default_thresholds()

    def get_historical_risk_patterns(
        self,
        status: Optional[str] = None,
        employment_type: Optional[str] = None,
        risk_level: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get historical risk data and patterns.

        Args:
            status: Filter by status (approved/rejected/pending)
            employment_type: Filter by employment type
            risk_level: Filter by risk level
            limit: Number of records
            offset: Pagination offset

        Returns:
            Dictionary with historical patterns and statistics
        """
        try:
            args = {
                "limit": limit,
                "offset": offset
            }
            if status:
                args["status"] = status
            if employment_type:
                args["employment_type"] = employment_type
            if risk_level:
                args["risk_level"] = risk_level

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_historical_risk_patterns", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting historical risk patterns: {e}")
            return {"error": str(e), "patterns": []}

    def get_anomaly_baselines(self) -> Dict[str, Any]:
        """Get statistical baselines for anomaly detection.

        Returns:
            Dictionary with statistical baselines
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_anomaly_baselines", {})
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting anomaly baselines: {e}")
            return self._default_baselines()

    def store_risk_assessment(
        self,
        application_id: str,
        dti_ratio: float,
        dti_risk_level: str,
        credit_risk_level: str,
        loan_amount_risk_level: str,
        anomalies_detected: List[str],
        risk_score: float,
        overall_risk_level: str,
        reasoning: str
    ) -> Dict[str, Any]:
        """Store financial risk assessment in database.

        Args:
            application_id: Application ID
            dti_ratio: Debt-to-income ratio
            dti_risk_level: DTI risk category
            credit_risk_level: Credit risk category
            loan_amount_risk_level: Loan amount risk category
            anomalies_detected: List of detected anomalies
            risk_score: Calculated risk score
            overall_risk_level: Overall risk level
            reasoning: Risk assessment reasoning

        Returns:
            Response from MCP server
        """
        try:
            args = {
                "application_id": application_id,
                "dti_ratio": dti_ratio,
                "dti_risk_level": dti_risk_level,
                "credit_risk_level": credit_risk_level,
                "loan_amount_risk_level": loan_amount_risk_level,
                "anomalies_detected": anomalies_detected,
                "risk_score": risk_score,
                "overall_risk_level": overall_risk_level,
                "reasoning": reasoning
            }

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("store_risk_assessment", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error storing risk assessment: {e}")
            return {"success": False, "error": str(e)}

    def get_risk_assessment(self, application_id: str) -> Dict[str, Any]:
        """Retrieve stored risk assessment by application ID.

        Args:
            application_id: Application ID

        Returns:
            Stored risk assessment data
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_risk_assessment", {
                "application_id": application_id
            })
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting risk assessment: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def _default_thresholds() -> Dict[str, Any]:
        """Return default risk thresholds as fallback."""
        return {
            "dti_thresholds": {
                "low_max": 36,
                "medium_max": 50,
                "high_max": 70,
            },
            "credit_score_thresholds": {
                "excellent": 750,
                "good": 700,
                "fair": 650,
                "poor": 600,
            },
            "loan_to_income_thresholds": {
                "low": 3.0,
                "medium": 5.0,
                "high": 8.0,
            },
            "age_thresholds": {
                "young_min": 18,
                "young_max": 25,
                "prime_min": 25,
                "prime_max": 60,
                "senior_min": 60,
            },
            "anomaly_thresholds": {
                "income_very_low": 15000,
                "income_very_high": 500000,
                "loan_extremely_high_multiplier": 10,
                "dti_critical": 70,
                "credit_critical": 550,
            },
        }

    @staticmethod
    def _default_baselines() -> Dict[str, Any]:
        """Return default anomaly baselines as fallback."""
        return {
            "age_distribution": {
                "mean": 40,
                "median": 38,
                "std_dev": 12,
                "min": 18,
                "max": 75,
            },
            "income_distribution": {
                "mean": 72000,
                "median": 65000,
                "std_dev": 35000,
                "min": 20000,
                "max": 500000,
            },
            "credit_score_distribution": {
                "mean": 710,
                "median": 720,
                "std_dev": 60,
                "min": 300,
                "max": 850,
            },
            "dti_distribution": {
                "mean": 38,
                "median": 35,
                "std_dev": 15,
                "min": 5,
                "max": 90,
            },
            "loan_to_income_distribution": {
                "mean": 4.2,
                "median": 3.8,
                "std_dev": 2.1,
                "min": 0.5,
                "max": 15,
            },
        }
