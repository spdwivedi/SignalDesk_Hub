import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

logger = logging.getLogger("SignalDesk.SLAEngine")

class SLAEngine:
    """
    SLA Monitoring and Alert Engine for SignalDesk Hub.
    Evaluates incident and request SLAs, tracking time-to-first-response and time-to-resolution metrics.
    """

    def __init__(self, default_response_sla_minutes: int = 15, default_resolution_sla_minutes: int = 120):
        self.default_response_sla_minutes = default_response_sla_minutes
        self.default_resolution_sla_minutes = default_resolution_sla_minutes
        self._sla_records: Dict[str, Dict[str, Any]] = {}

    def register_ticket(
        self,
        ticket_id: str,
        priority: str = "MEDIUM",
        created_at: Optional[datetime] = None,
        custom_response_sla_min: Optional[int] = None,
        custom_resolution_sla_min: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Registers a ticket for SLA tracking.
        """
        now = created_at or datetime.now(timezone.utc)
        
        # Priority multipliers
        priority_multipliers = {
            "CRITICAL": 0.25,
            "HIGH": 0.5,
            "MEDIUM": 1.0,
            "LOW": 2.0
        }
        multiplier = priority_multipliers.get(priority.upper(), 1.0)

        resp_sla = custom_response_sla_min or int(self.default_response_sla_minutes * multiplier)
        reso_sla = custom_resolution_sla_min or int(self.default_resolution_sla_minutes * multiplier)

        record = {
            "ticket_id": ticket_id,
            "priority": priority.upper(),
            "created_at": now.isoformat(),
            "response_sla_minutes": resp_sla,
            "resolution_sla_minutes": reso_sla,
            "first_responded_at": None,
            "resolved_at": None,
            "status": "OPEN",
            "is_response_breached": False,
            "is_resolution_breached": False
        }
        
        self._sla_records[ticket_id] = record
        logger.info(f"SLA registered for ticket {ticket_id} [Priority: {priority}]")
        return record

    def record_response(self, ticket_id: str, responded_at: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Records the first response time for a registered ticket.
        """
        if ticket_id not in self._sla_records:
            raise KeyError(f"Ticket {ticket_id} not registered in SLA engine.")
        
        record = self._sla_records[ticket_id]
        if record["first_responded_at"] is None:
            now = responded_at or datetime.now(timezone.utc)
            record["first_responded_at"] = now.isoformat()
            
            created_dt = datetime.fromisoformat(record["created_at"])
            elapsed_minutes = (now - created_dt).total_seconds() / 60.0
            if elapsed_minutes > record["response_sla_minutes"]:
                record["is_response_breached"] = True
                logger.warning(f"Response SLA BREACHED for ticket {ticket_id}: {elapsed_minutes:.1f}m vs {record['response_sla_minutes']}m limit")
            else:
                logger.info(f"Response SLA MET for ticket {ticket_id}: {elapsed_minutes:.1f}m")

        return record

    def record_resolution(self, ticket_id: str, resolved_at: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Records the resolution time for a ticket.
        """
        if ticket_id not in self._sla_records:
            raise KeyError(f"Ticket {ticket_id} not registered in SLA engine.")
            
        record = self._sla_records[ticket_id]
        now = resolved_at or datetime.now(timezone.utc)
        record["resolved_at"] = now.isoformat()
        record["status"] = "RESOLVED"

        created_dt = datetime.fromisoformat(record["created_at"])
        elapsed_minutes = (now - created_dt).total_seconds() / 60.0
        if elapsed_minutes > record["resolution_sla_minutes"]:
            record["is_resolution_breached"] = True
            logger.warning(f"Resolution SLA BREACHED for ticket {ticket_id}: {elapsed_minutes:.1f}m vs {record['resolution_sla_minutes']}m limit")
        else:
            logger.info(f"Resolution SLA MET for ticket {ticket_id}: {elapsed_minutes:.1f}m")

        return record

    def evaluate_all_slas(self, current_time: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """
        Evaluates active open tickets for response or resolution breaches.
        """
        now = current_time or datetime.now(timezone.utc)
        breaches = []

        for ticket_id, record in self._sla_records.items():
            if record["status"] == "RESOLVED":
                continue

            created_dt = datetime.fromisoformat(record["created_at"])
            elapsed_minutes = (now - created_dt).total_seconds() / 60.0

            # Check response breach if not responded yet
            if record["first_responded_at"] is None and elapsed_minutes > record["response_sla_minutes"]:
                record["is_response_breached"] = True
                breaches.append({
                    "ticket_id": ticket_id,
                    "breach_type": "RESPONSE",
                    "elapsed_minutes": round(elapsed_minutes, 2),
                    "target_minutes": record["response_sla_minutes"]
                })

            # Check resolution breach
            if elapsed_minutes > record["resolution_sla_minutes"]:
                record["is_resolution_breached"] = True
                breaches.append({
                    "ticket_id": ticket_id,
                    "breach_type": "RESOLUTION",
                    "elapsed_minutes": round(elapsed_minutes, 2),
                    "target_minutes": record["resolution_sla_minutes"]
                })

        return breaches

    def get_ticket_status(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        """
        Returns SLA status details for a ticket.
        """
        return self._sla_records.get(ticket_id)