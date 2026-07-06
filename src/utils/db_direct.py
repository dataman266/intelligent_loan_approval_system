"""Direct database access for Streamlit app"""
import os
import logging
from typing import Optional, Dict, List, Any

logger = logging.getLogger(__name__)

try:
    import sqlalchemy as sa
    from sqlalchemy import create_engine, text
    SQLALCHEMY_AVAILABLE = True
except ImportError:
    SQLALCHEMY_AVAILABLE = False


class DirectDatabaseAccess:
    """Direct database access wrapper"""

    def __init__(self):
        self.engine = None
        self.available = False
        self._initialize()

    def _initialize(self):
        """Initialize database connection"""
        if not SQLALCHEMY_AVAILABLE:
            logger.warning("SQLAlchemy not available, database access disabled")
            return

        try:
            db_host = os.getenv("DB_HOST", "localhost")
            db_user = os.getenv("DB_USER", "root")
            db_password = os.getenv("DB_PASSWORD", "")
            db_name = os.getenv("DB_NAME", "test_db")
            db_port = os.getenv("DB_PORT", "3306")

            # Build MySQL URL
            if db_password:
                connection_url = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
            else:
                connection_url = f"mysql+pymysql://{db_user}@{db_host}:{db_port}/{db_name}"

            self.engine = create_engine(connection_url, echo=False, pool_pre_ping=True)

            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            self.available = True
            logger.info("Direct database connection established")

        except Exception as e:
            logger.warning(f"Could not establish direct database connection: {e}")
            self.available = False

    def list_applications(
        self,
        status: Optional[str] = None,
        employment_type: Optional[str] = None,
        location: Optional[str] = None,
        credit_score_min: Optional[int] = None,
        credit_score_max: Optional[int] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Query applications from database"""
        if not self.available or not self.engine:
            return []

        try:
            query = """
                SELECT * FROM loan_applications
                WHERE (is_deleted = FALSE OR is_deleted IS NULL)
            """
            params = {}

            if status:
                query += " AND status = :status"
                params["status"] = status
            if employment_type:
                query += " AND employment_type = :employment_type"
                params["employment_type"] = employment_type
            if location:
                query += " AND location = :location"
                params["location"] = location
            if credit_score_min is not None:
                query += " AND credit_score >= :credit_score_min"
                params["credit_score_min"] = credit_score_min
            if credit_score_max is not None:
                query += " AND credit_score <= :credit_score_max"
                params["credit_score_max"] = credit_score_max

            query += " ORDER BY application_timestamp DESC LIMIT :limit OFFSET :offset"
            params["limit"] = limit
            params["offset"] = offset

            with self.engine.connect() as conn:
                result = conn.execute(text(query), params)
                rows = result.fetchall()
                return [dict(row._mapping) for row in rows]

        except Exception as e:
            logger.error(f"Error listing applications from database: {e}")
            return []

    def update_application_status(
        self,
        application_id: str,
        status: str,
        approval_reason: Optional[str] = None
    ) -> bool:
        """Update application status in database"""
        if not self.available or not self.engine:
            return False

        try:
            query = """
                UPDATE loan_applications
                SET status = :status, updated_timestamp = NOW()
            """
            params = {"status": status, "application_id": application_id}

            if approval_reason:
                query += ", approval_reason = :approval_reason"
                params["approval_reason"] = approval_reason

            query += " WHERE application_id = :application_id"

            with self.engine.connect() as conn:
                conn.execute(text(query), params)
                conn.commit()
            return True

        except Exception as e:
            logger.error(f"Error updating application status: {e}")
            return False


# Singleton instance
db_access = DirectDatabaseAccess()
