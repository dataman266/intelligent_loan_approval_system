"""Notification System MCP Client - Compliance notifications via MCP"""

import json
import logging
from typing import Dict, Any, Optional, List

from .mcp_server_manager import MCPServerManager, get_mcp_manager

logger = logging.getLogger(__name__)


class NotificationSystemMCPClient:
    """Client for Notification System MCP server."""

    def __init__(self, manager: Optional[MCPServerManager] = None):
        """Initialize Notification System MCP client.

        Args:
            manager: MCPServerManager instance (uses global if None)
        """
        self.manager = manager or get_mcp_manager()
        self.server_name = "notification-system-mcp"

    def create_notification(
        self,
        case_id: str,
        action_type: str,
        summary: str,
        timestamp: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new notification for a compliance case.

        Args:
            case_id: Case ID for the notification
            action_type: Type of action
            summary: Notification summary/message
            timestamp: ISO timestamp (optional)

        Returns:
            Response with notification details
        """
        try:
            args = {
                "case_id": case_id,
                "action_type": action_type,
                "summary": summary
            }
            if timestamp:
                args["timestamp"] = timestamp

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("create_notification", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error creating notification: {e}")
            return {"success": False, "error": str(e)}

    def get_notifications(
        self,
        case_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get notifications for a specific case.

        Args:
            case_id: Case ID to retrieve notifications for
            limit: Maximum number of notifications
            offset: Pagination offset

        Returns:
            Dictionary with notifications list
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_notifications", {
                "case_id": case_id,
                "limit": limit,
                "offset": offset
            })
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting notifications: {e}")
            return {"success": False, "error": str(e), "notifications": []}

    def update_notification_status(
        self,
        notification_id: str,
        status: str
    ) -> Dict[str, Any]:
        """Update notification status (read, archived, etc).

        Args:
            notification_id: Notification ID to update
            status: New status (sent, read, archived)

        Returns:
            Response from MCP server
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("update_notification_status", {
                "notification_id": notification_id,
                "status": status
            })
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error updating notification status: {e}")
            return {"success": False, "error": str(e)}

    def execute_compliance_action(
        self,
        case_id: str,
        action_type: str,
        parameters: Optional[Dict] = None,
        executed_by: Optional[str] = None
    ) -> Dict[str, Any]:
        """Execute a compliance action on a case.

        Args:
            case_id: Case ID
            action_type: Type of action to execute
            parameters: Action parameters
            executed_by: User executing the action

        Returns:
            Response with action details
        """
        try:
            args = {
                "case_id": case_id,
                "action_type": action_type
            }
            if parameters:
                args["parameters"] = parameters
            if executed_by:
                args["executed_by"] = executed_by

            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("execute_compliance_action", args)
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error executing compliance action: {e}")
            return {"success": False, "error": str(e)}

    def get_case_status(self, case_id: str) -> Dict[str, Any]:
        """Get current status of a compliance case.

        Args:
            case_id: Case ID to get status for

        Returns:
            Case status data with actions and notifications
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_case_status", {
                "case_id": case_id
            })
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting case status: {e}")
            return {"success": False, "error": str(e)}

    def get_compliance_actions(self) -> Dict[str, Any]:
        """Get list of available compliance actions.

        Returns:
            Dictionary with available actions
        """
        try:
            conn = self.manager.get_connection(self.server_name)
            result = conn.call_tool("get_compliance_actions", {})
            return json.loads(result) if isinstance(result, str) else result
        except Exception as e:
            logger.error(f"Error getting compliance actions: {e}")
            return self._default_actions()

    @staticmethod
    def _default_actions() -> Dict[str, Any]:
        """Return default compliance actions as fallback."""
        return {
            "available_actions": [
                {
                    "id": "approve_disburse",
                    "name": "Approve & Disburse",
                    "description": "Approve loan and disburse funds",
                    "category": "approval"
                },
                {
                    "id": "reject_application",
                    "name": "Reject Application",
                    "description": "Reject the loan application",
                    "category": "rejection"
                },
                {
                    "id": "request_review",
                    "name": "Request Manual Review",
                    "description": "Route to underwriting team for manual review",
                    "category": "review"
                },
                {
                    "id": "request_collateral",
                    "name": "Request Collateral",
                    "description": "Request collateral for conditional approval",
                    "category": "verification"
                },
                {
                    "id": "request_income_verification",
                    "name": "Request Income Verification",
                    "description": "Request income verification documents",
                    "category": "verification"
                },
                {
                    "id": "compliance_audit",
                    "name": "Compliance Audit",
                    "description": "Flag for compliance audit review",
                    "category": "audit"
                }
            ],
            "action_categories": {
                "approval": "Application approval actions",
                "rejection": "Application rejection actions",
                "review": "Manual review actions",
                "verification": "Verification request actions",
                "audit": "Compliance audit actions"
            }
        }
