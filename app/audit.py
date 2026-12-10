"""
SignalDesk Hub - Audit Logging Engine
Provides structured audit trail logging, event models, and audit helpers.
"""

from datetime import datetime, timezone
import json
import logging
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("signaldesk.audit")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[AUDIT] %(asctime)s - %(levelname)s - %(message)s"))
    logger.addHandler(handler)


class AuditEvent(BaseModel):
    """
    Standardized audit event record model following Pydantic V2.
    """
    event_id: Optional[str] = Field(default=None, description="Unique identifier for the audit event")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Timestamp of the audit event")
    actor: str = Field(default="system", description="User or service acting")
    action: str = Field(..., description="Action performed (e.g. CREATE, UPDATE, DELETE, ACCESS)")
    resource_type: str = Field(..., description="Resource entity type affected")
    resource_id: Optional[str] = Field(default=None, description="Target resource identifier")
    details: Dict[str, Any] = Field(default_factory=dict, description="Contextual payload or metadata")
    status: str = Field(default="SUCCESS", description="Execution outcome: SUCCESS, FAILURE, WARN")
    ip_address: Optional[str] = Field(default=None, description="Request originating IP if applicable")

    def to_json_str(self) -> str:
        """Serialize event to JSON string formatted for stdout or DB storage."""
        return self.model_dump_json()


class AuditLogger:
    """
    Centralized Audit Logger for recorded operational actions across SignalDesk Hub.
    """

    def __init__(self, service_name: str = "SignalDesk_Hub"):
        self.service_name = service_name

    def log_event(
        self,
        action: str,
        resource_type: str,
        actor: str = "system",
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        status: str = "SUCCESS",
        ip_address: Optional[str] = None,
    ) -> AuditEvent:
        """
        Construct and log an audit event.
        """
        event = AuditEvent(
            actor=actor,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            status=status,
            ip_address=ip_address,
        )
        logger.info(
            f"[{self.service_name}] [{event.status}] {event.action} on "
            f"{event.resource_type}:{event.resource_id or 'N/A'} by {event.actor} - "
            f"Details: {json.dumps(event.details)}"
        )
        return event


# Default global instance for application auditing
audit_logger = AuditLogger()