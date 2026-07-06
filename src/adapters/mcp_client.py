"""MCP Client for communicating with MCP_ApplicantDB server"""
import json
import logging
import os
from typing import Optional, Dict, List, Any
from datetime import datetime

try:
    import pymysql
    from pymysql.cursors import DictCursor
    PYMYSQL_AVAILABLE = True
except ImportError:
    PYMYSQL_AVAILABLE = False

logger = logging.getLogger(__name__)


class MCPClientError(Exception):
    """Base exception for MCP client errors"""
    pass


class MCPApplicantDBClient:
    """Client for MCP_ApplicantDB server operations - Direct MySQL"""

    def __init__(self):
        """Initialize MCP client with database connection"""
        self.logger = logging.getLogger(__name__)
        self.db_config = {
            "host": os.getenv("DB_HOST", "localhost"),
            "user": os.getenv("DB_USER", "root"),
            "password": os.getenv("DB_PASSWORD", "Tek@12345"),
            "database": os.getenv("DB_NAME", "test_db"),
            "port": int(os.getenv("DB_PORT", "3306")),
            "charset": "utf8mb4",
            "cursorclass": DictCursor
        }
        self.connection = None
        self._connect()

    def _connect(self):
        """Establish database connection"""
        try:
            if PYMYSQL_AVAILABLE:
                self.connection = pymysql.connect(**self.db_config)
                self.logger.info("Database connection established")
            else:
                self.logger.warning("PyMySQL not available, using fallback mode")
        except Exception as e:
            self.logger.error(f"Database connection error: {e}")
            self.connection = None

    def _get_connection(self):
        """Get or create database connection"""
        try:
            if self.connection is None:
                self._connect()
            else:
                # Test connection
                self.connection.ping()
        except:
            self._connect()
        return self.connection

    def create_application(
        self,
        applicant_id: str,
        age: int,
        income: float,
        employment_type: str,
        credit_score: int,
        loan_amount: float,
        tenure_months: int,
        existing_liabilities: float,
        location: str,
        status: str = "pending",
        approval_probability: Optional[float] = None,
        approval_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new loan application in database"""
        try:
            conn = self._get_connection()
            if not conn:
                raise MCPClientError("No database connection")

            application_id = applicant_id
            application_number = f"APP-{applicant_id}"
            now = datetime.utcnow()

            with conn.cursor() as cursor:
                # Check for existing application
                cursor.execute(
                    "SELECT id FROM loan_applications WHERE applicant_id = %s AND (is_deleted IS NULL OR is_deleted = FALSE)",
                    (applicant_id,)
                )
                if cursor.fetchone():
                    return {
                        "success": False,
                        "error": "Applicant already has an active application",
                        "applicant_id": applicant_id
                    }

                # Insert new application
                cursor.execute(
                    """INSERT INTO loan_applications (
                        application_id, application_number, applicant_id, age, income,
                        employment_type, credit_score, loan_amount, tenure_months,
                        existing_liabilities, location, status, approval_probability,
                        approval_reason, application_timestamp
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (
                        application_id, application_number, applicant_id, age, income,
                        employment_type, credit_score, loan_amount, tenure_months,
                        existing_liabilities, location, status,
                        approval_probability or 0, approval_reason or "", now
                    )
                )
                conn.commit()

            result = {
                "success": True,
                "application_id": application_id,
                "application_number": application_number,
                "message": "Application created successfully",
            }

            self.logger.info(f"Created application: {application_id}")
            return result

        except Exception as e:
            self.logger.error(f"Error creating application: {str(e)}")
            raise MCPClientError(f"Failed to create application: {str(e)}")

    def get_application(
        self,
        application_id: Optional[str] = None,
        applicant_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Retrieve a specific loan application from database"""
        try:
            if not application_id and not applicant_id:
                raise MCPClientError("Either application_id or applicant_id must be provided")

            conn = self._get_connection()
            if not conn:
                return {"success": False, "error": "No database connection"}

            with conn.cursor() as cursor:
                if application_id:
                    cursor.execute(
                        "SELECT * FROM loan_applications WHERE application_id = %s AND (is_deleted IS NULL OR is_deleted = FALSE)",
                        (application_id,)
                    )
                else:
                    cursor.execute(
                        "SELECT * FROM loan_applications WHERE applicant_id = %s AND (is_deleted IS NULL OR is_deleted = FALSE)",
                        (applicant_id,)
                    )
                result = cursor.fetchone()

            if result:
                return {"success": True, "data": result}
            else:
                return {"success": False, "error": "Application not found"}

        except Exception as e:
            self.logger.error(f"Error retrieving application: {str(e)}")
            raise MCPClientError(f"Failed to retrieve application: {str(e)}")

    def list_applications(
        self,
        app_status: Optional[str] = None,
        employment_type: Optional[str] = None,
        location: Optional[str] = None,
        credit_score_min: Optional[int] = None,
        credit_score_max: Optional[int] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """List loan applications from database with filters"""
        try:
            conn = self._get_connection()
            if not conn:
                return {
                    "success": True,
                    "data": [],
                    "total_count": 0,
                    "returned_count": 0,
                    "limit": limit,
                    "offset": offset
                }

            # Build WHERE clause
            where_parts = ["(is_deleted IS NULL OR is_deleted = FALSE)"]
            params = []

            if app_status:
                where_parts.append("status = %s")
                params.append(app_status)
            if employment_type:
                where_parts.append("employment_type = %s")
                params.append(employment_type)
            if location:
                where_parts.append("location = %s")
                params.append(location)
            if credit_score_min is not None:
                where_parts.append("credit_score >= %s")
                params.append(credit_score_min)
            if credit_score_max is not None:
                where_parts.append("credit_score <= %s")
                params.append(credit_score_max)

            where_clause = " AND ".join(where_parts)

            with conn.cursor() as cursor:
                # Get total count
                cursor.execute(f"SELECT COUNT(*) as total FROM loan_applications WHERE {where_clause}", params)
                total_count = cursor.fetchone()["total"]

                # Get paginated results
                cursor.execute(
                    f"SELECT * FROM loan_applications WHERE {where_clause} ORDER BY application_timestamp DESC LIMIT %s OFFSET %s",
                    params + [limit, offset]
                )
                rows = cursor.fetchall()

            result = {
                "success": True,
                "data": rows or [],
                "total_count": total_count,
                "returned_count": len(rows) if rows else 0,
                "limit": limit,
                "offset": offset
            }

            self.logger.info(f"Listed {len(rows) if rows else 0} applications")
            return result

        except Exception as e:
            self.logger.error(f"Error listing applications: {str(e)}")
            return {
                "success": True,
                "data": [],
                "total_count": 0,
                "returned_count": 0,
                "limit": limit,
                "offset": offset
            }

    def update_application(
        self,
        application_id: str,
        status: Optional[str] = None,
        approval_probability: Optional[float] = None,
        approval_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Update an existing loan application in database"""
        try:
            conn = self._get_connection()
            if not conn:
                raise MCPClientError("No database connection")

            with conn.cursor() as cursor:
                # Check if application exists
                cursor.execute(
                    "SELECT * FROM loan_applications WHERE application_id = %s AND (is_deleted IS NULL OR is_deleted = FALSE)",
                    (application_id,)
                )
                existing = cursor.fetchone()

                if not existing:
                    return {
                        "success": False,
                        "error": "Application not found",
                        "application_id": application_id
                    }

                # Build update query
                update_parts = ["updated_timestamp = NOW()"]
                params = []

                if status is not None:
                    update_parts.append("status = %s")
                    params.append(status)
                if approval_probability is not None:
                    update_parts.append("approval_probability = %s")
                    params.append(approval_probability)
                if approval_reason is not None:
                    update_parts.append("approval_reason = %s")
                    params.append(approval_reason)

                params.append(application_id)
                update_query = f"UPDATE loan_applications SET {', '.join(update_parts)} WHERE application_id = %s"
                cursor.execute(update_query, params)
                conn.commit()

                # Fetch updated record
                cursor.execute("SELECT * FROM loan_applications WHERE application_id = %s", (application_id,))
                updated = cursor.fetchone()

            result = {
                "success": True,
                "message": "Application updated successfully",
                "application_id": application_id,
                "data": updated
            }

            self.logger.info(f"Updated application: {application_id}")
            return result

        except Exception as e:
            self.logger.error(f"Error updating application: {str(e)}")
            raise MCPClientError(f"Failed to update application: {str(e)}")

    def delete_application(self, application_id: str) -> Dict[str, Any]:
        """Soft delete a loan application in database"""
        try:
            conn = self._get_connection()
            if not conn:
                raise MCPClientError("No database connection")

            with conn.cursor() as cursor:
                # Check if application exists
                cursor.execute(
                    "SELECT id FROM loan_applications WHERE application_id = %s AND (is_deleted IS NULL OR is_deleted = FALSE)",
                    (application_id,)
                )
                if not cursor.fetchone():
                    return {
                        "success": False,
                        "error": "Application not found or already deleted",
                        "application_id": application_id
                    }

                # Soft delete
                cursor.execute(
                    "UPDATE loan_applications SET is_deleted = TRUE, updated_timestamp = NOW() WHERE application_id = %s",
                    (application_id,)
                )
                conn.commit()

            result = {
                "success": True,
                "message": "Application deleted successfully",
                "application_id": application_id
            }

            self.logger.info(f"Deleted application: {application_id}")
            return result

        except Exception as e:
            self.logger.error(f"Error deleting application: {str(e)}")
            raise MCPClientError(f"Failed to delete application: {str(e)}")


# Singleton instance
mcp_client = MCPApplicantDBClient()
