"""Applicant DB MCP Client - Loan application CRUD operations via MCP"""

import json
import logging
from typing import Dict, Any, Optional, List

from .mcp_server_manager import MCPServerManager, get_mcp_manager

logger = logging.getLogger(__name__)


class ApplicantDBMCPClient:
    """Client for Applicant DB MCP server."""

    def __init__(self, manager: Optional[MCPServerManager] = None):
        """Initialize Applicant DB MCP client.

        Args:
            manager: MCPServerManager instance (uses global if None)
        """
        self.manager = manager or get_mcp_manager()
        self.server_name = "applicant-db-mcp"

    def create_application(self, application_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new loan application in the database.

        Args:
            application_data: Application data dictionary with:
                - applicant_id, age, income, employment_type
                - credit_score, loan_amount, tenure_months
                - existing_liabilities, location, status (optional)
                - approval_probability (optional), approval_reason (optional)

        Returns:
            Response with application_id and details
        """
        try:
            required_fields = [
                "applicant_id", "age", "income", "employment_type",
                "credit_score", "loan_amount", "tenure_months",
                "existing_liabilities", "location"
            ]

            for field in required_fields:
                if field not in application_data:
                    raise ValueError(f"Missing required field: {field}")

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("create_application", application_data)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error creating application: {e}")
            return {"success": False, "error": str(e)}

    def get_application(
        self,
        application_id: Optional[str] = None,
        applicant_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Retrieve a specific loan application by ID.

        Args:
            application_id: Application ID
            applicant_id: Applicant ID

        Returns:
            Application data
        """
        try:
            if not application_id and not applicant_id:
                raise ValueError("Either application_id or applicant_id must be provided")

            args = {}
            if application_id:
                args["application_id"] = application_id
            if applicant_id:
                args["applicant_id"] = applicant_id

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_application", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting application: {e}")
            return {"success": False, "error": str(e)}

    def list_applications(
        self,
        status: Optional[str] = None,
        employment_type: Optional[str] = None,
        location: Optional[str] = None,
        credit_score_min: Optional[float] = None,
        credit_score_max: Optional[float] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """List loan applications with optional filters.

        Args:
            status: Filter by status (pending/approved/rejected)
            employment_type: Filter by employment type
            location: Filter by location
            credit_score_min: Minimum credit score
            credit_score_max: Maximum credit score
            limit: Number of records to return
            offset: Pagination offset

        Returns:
            Dictionary with applications list and metadata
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
            if location:
                args["location"] = location
            if credit_score_min is not None:
                args["credit_score_min"] = credit_score_min
            if credit_score_max is not None:
                args["credit_score_max"] = credit_score_max

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("list_applications", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error listing applications: {e}")
            return {"success": False, "error": str(e), "data": []}

    def update_application(
        self,
        application_id: str,
        status: Optional[str] = None,
        approval_probability: Optional[float] = None,
        approval_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Update loan application status or decision.

        Args:
            application_id: Application ID to update
            status: New status (pending/approved/rejected)
            approval_probability: Approval probability (0-1)
            approval_reason: Reason for decision

        Returns:
            Updated application data
        """
        try:
            args = {"application_id": application_id}
            if status is not None:
                args["status"] = status
            if approval_probability is not None:
                args["approval_probability"] = approval_probability
            if approval_reason is not None:
                args["approval_reason"] = approval_reason

            if len(args) == 1:  # Only application_id provided
                raise ValueError("At least one field to update must be provided")

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("update_application", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error updating application: {e}")
            return {"success": False, "error": str(e)}

    def delete_application(self, application_id: str) -> Dict[str, Any]:
        """Soft delete a loan application (mark as deleted).

        Args:
            application_id: Application ID to delete

        Returns:
            Response confirming deletion
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("delete_application", {
                "application_id": application_id
            })
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error deleting application: {e}")
            return {"success": False, "error": str(e)}
