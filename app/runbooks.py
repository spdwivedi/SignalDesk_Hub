import os
import json
import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

logger = logging.getLogger("runbooks")
logger.setLevel(logging.INFO)

class RunbookStep(BaseModel):
    step_id: str
    name: str
    action: str
    params: Dict[str, Any] = Field(default_factory=dict)
    timeout_seconds: int = 30
    retry_count: int = 0

class RunbookDefinition(BaseModel):
    runbook_id: str
    title: str
    description: str
    steps: List[RunbookStep]
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

class RunbookExecutionResult(BaseModel):
    runbook_id: str
    status: str  # "SUCCESS", "FAILED", "RUNNING"
    executed_steps: List[Dict[str, Any]] = Field(default_factory=list)
    error_message: Optional[str] = None
    completed_at: Optional[str] = None

class RunbookEngine:
    """
    Automated execution engine for operating runbooks in SignalDesk Hub.
    Handles step-by-step dispatching, error logging, and validation.
    """
    def __init__(self):
        self.registry: Dict[str, RunbookDefinition] = {}

    def register_runbook(self, definition: RunbookDefinition) -> None:
        self.registry[definition.runbook_id] = definition
        logger.info(f"Registered runbook: {definition.runbook_id} ({definition.title})")

    def get_runbook(self, runbook_id: str) -> Optional[RunbookDefinition]:
        return self.registry.get(runbook_id)

    def list_runbooks(self) -> List[Dict[str, Any]]:
        return [
            {
                "runbook_id": rb.runbook_id,
                "title": rb.title,
                "description": rb.description,
                "step_count": len(rb.steps)
            }
            for rb in self.registry.values()
        ]

    async def execute_runbook(self, runbook_id: str, context: Dict[str, Any]) -> RunbookExecutionResult:
        runbook = self.get_runbook(runbook_id)
        if not runbook:
            return RunbookExecutionResult(
                runbook_id=runbook_id,
                status="FAILED",
                error_message=f"Runbook with ID '{runbook_id}' not found."
            )

        executed_steps = []
        for step in runbook.steps:
            step_result = {
                "step_id": step.step_id,
                "name": step.name,
                "started_at": datetime.utcnow().isoformat(),
                "status": "PENDING"
            }
            try:
                # Execute specific runbook action
                await self._execute_step_action(step, context)
                step_result["status"] = "SUCCESS"
                step_result["completed_at"] = datetime.utcnow().isoformat()
            except Exception as e:
                logger.error(f"Error executing step {step.step_id} in runbook {runbook_id}: {str(e)}")
                step_result["status"] = "FAILED"
                step_result["error"] = str(e)
                executed_steps.append(step_result)
                return RunbookExecutionResult(
                    runbook_id=runbook_id,
                    status="FAILED",
                    executed_steps=executed_steps,
                    error_message=f"Step '{step.name}' failed: {str(e)}",
                    completed_at=datetime.utcnow().isoformat()
                )
            executed_steps.append(step_result)

        return RunbookExecutionResult(
            runbook_id=runbook_id,
            status="SUCCESS",
            executed_steps=executed_steps,
            completed_at=datetime.utcnow().isoformat()
        )

    async def _execute_step_action(self, step: RunbookStep, context: Dict[str, Any]) -> None:
        """
        Internal step runner evaluating action types.
        """
        logger.info(f"Executing step action: {step.action} with params: {step.params}")
        if step.action == "log_notice":
            msg = step.params.get("message", "Runbook action log.")
            logger.info(f"[Runbook Log]: {msg}")
        elif step.action == "sleep":
            duration = step.params.get("duration", 1)
            await asyncio.sleep(duration)
        elif step.action == "validate_context_key":
            key = step.params.get("key")
            if key not in context:
                raise ValueError(f"Required context key '{key}' is missing.")
        else:
            # Default no-op / simulated action handler
            await asyncio.sleep(0.1)

# Default global instance
runbook_engine = RunbookEngine()

# Pre-register default operational runbook
runbook_engine.register_runbook(
    RunbookDefinition(
        runbook_id="system_health_audit",
        title="System Health Audit Runbook",
        description="Performs initial system diagnostic check and context key validations.",
        steps=[
            RunbookStep(
                step_id="step_1",
                name="Check Health Baseline",
                action="log_notice",
                params={"message": "Initiating system health audit baseline."}
            ),
            RunbookStep(
                step_id="step_2",
                name="Validate Target Signal Context",
                action="validate_context_key",
                params={"key": "target_channel"}
            )
        ]
    )
)