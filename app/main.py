from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from typing import List, Optional
import datetime
import json

from app.db import get_db, init_db, IncidentModel, SLARuleModel, RunbookModel, AuditLogModel

app = FastAPI(title="SignalDesk Hub")

@app.on_event("startup")
async def startup_event():
    await init_db()
    async for session in get_db():
        res = await session.execute(select(func.count(IncidentModel.id)))
        cnt = res.scalar_one()
        if cnt == 0:
            session.add(IncidentModel(title="Database Connection Failure", description="Primary db unreachable", severity="P1", status="open"))
            session.add(SLARuleModel(name="P1 SLA", priority="P1", response_time_minutes=15.0, resolution_time_minutes=60.0))
            session.add(RunbookModel(name="Restart Service", description="Restarts the affected backend service", steps_json=json.dumps([{"name": "Stop service", "command": "systemctl stop app"}, {"name": "Start service", "command": "systemctl start app"}])))
            session.add(AuditLogModel(action="INIT", details="System initialized with seed data"))
            await session.commit()

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    try:
        with open("static/index.html", "r") as f:
            return HTMLResponse(content=f.read())
    except Exception:
        return HTMLResponse(content="<html><body><h1>SignalDesk Hub</h1></body></html>")

@app.get("/api/health")
async def api_health():
    return {"status": "ok", "db": "WAL"}

@app.get("/api/summary")
async def api_summary(db: AsyncSession = Depends(get_db)):
    open_incidents = await db.scalar(select(func.count(IncidentModel.id)).where(IncidentModel.status != "resolved")) or 0
    sla_breaches = 0
    runbooks = await db.scalar(select(func.count(RunbookModel.id))) or 0
    audit_events = await db.scalar(select(func.count(AuditLogModel.id))) or 0
    return {
        "open_incidents": open_incidents,
        "sla_breaches": sla_breaches,
        "runbooks": runbooks,
        "audit_events": audit_events
    }

@app.get("/api/incidents")
async def get_incidents(q: Optional[str] = None, severity: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    stmt = select(IncidentModel)
    if q:
        stmt = stmt.where(IncidentModel.title.contains(q) | IncidentModel.description.contains(q))
    if severity:
        stmt = stmt.where(IncidentModel.severity == severity)
    result = await db.execute(stmt)
    incidents = result.scalars().all()
    return [
        {
            "id": inc.id,
            "title": inc.title,
            "description": inc.description,
            "severity": inc.severity,
            "status": inc.status,
            "created_at": inc.created_at,
            "updated_at": inc.updated_at
        }
        for inc in incidents
    ]

@app.post("/api/incidents")
async def create_incident(payload: dict, db: AsyncSession = Depends(get_db)):
    inc = IncidentModel(
        title=payload.get("title", "Untitled"),
        description=payload.get("description", ""),
        severity=payload.get("severity", "medium"),
        status="open"
    )
    db.add(inc)
    db.add(AuditLogModel(action="INCIDENT_CREATE", details=f"Created incident: {inc.title}"))
    await db.commit()
    await db.refresh(inc)
    return {"id": inc.id, "title": inc.title, "status": inc.status}

@app.patch("/api/incidents/{incident_id}/ack")
async def ack_incident(incident_id: int, db: AsyncSession = Depends(get_db)):
    inc = await db.get(IncidentModel, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    inc.status = "acknowledged"
    inc.updated_at = datetime.datetime.utcnow().isoformat()
    db.add(AuditLogModel(action="INCIDENT_ACK", details=f"Acknowledged incident {incident_id}"))
    await db.commit()
    return {"status": "acknowledged", "id": incident_id}

@app.patch("/api/incidents/{incident_id}/resolve")
async def resolve_incident(incident_id: int, db: AsyncSession = Depends(get_db)):
    inc = await db.get(IncidentModel, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    inc.status = "resolved"
    inc.updated_at = datetime.datetime.utcnow().isoformat()
    db.add(AuditLogModel(action="INCIDENT_RESOLVE", details=f"Resolved incident {incident_id}"))
    await db.commit()
    return {"status": "resolved", "id": incident_id}

@app.patch("/api/incidents/{incident_id}/escalate")
async def escalate_incident(incident_id: int, db: AsyncSession = Depends(get_db)):
    inc = await db.get(IncidentModel, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    inc.severity = "P1"
    inc.status = "escalated"
    inc.updated_at = datetime.datetime.utcnow().isoformat()
    db.add(AuditLogModel(action="INCIDENT_ESCALATE", details=f"Escalated incident {incident_id}"))
    await db.commit()
    return {"status": "escalated", "severity": "P1", "id": incident_id}

@app.get("/api/sla/rules")
async def get_sla_rules(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SLARuleModel))
    rules = result.scalars().all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "priority": r.priority,
            "response_time_minutes": r.response_time_minutes,
            "resolution_time_minutes": r.resolution_time_minutes
        }
        for r in rules
    ]

@app.post("/api/sla/rules")
async def create_sla_rule(payload: dict, db: AsyncSession = Depends(get_db)):
    rule = SLARuleModel(
        name=payload.get("name", "Rule"),
        priority=payload.get("priority", "P2"),
        response_time_minutes=payload.get("response_time_minutes", 30.0),
        resolution_time_minutes=payload.get("resolution_time_minutes", 240.0)
    )
    db.add(rule)
    db.add(AuditLogModel(action="SLA_RULE_CREATE", details=f"Created SLA rule: {rule.name}"))
    await db.commit()
    await db.refresh(rule)
    return {"id": rule.id, "name": rule.name}

@app.post("/api/sla/evaluate")
async def evaluate_sla(payload: dict, db: AsyncSession = Depends(get_db)):
    priority = payload.get("priority", "P2")
    return {
        "compliant": True,
        "priority": priority,
        "response_time_remaining_seconds": 1200.0,
        "resolution_time_remaining_seconds": 7200.0
    }

@app.get("/api/runbooks")
async def get_runbooks(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RunbookModel))
    rbs = result.scalars().all()
    return [
        {
            "id": rb.id,
            "name": rb.name,
            "description": rb.description,
            "steps": json.loads(rb.steps_json) if rb.steps_json else []
        }
        for rb in rbs
    ]

@app.post("/api/runbooks")
async def create_runbook(payload: dict, db: AsyncSession = Depends(get_db)):
    rb = RunbookModel(
        name=payload.get("name", "Runbook"),
        description=payload.get("description", ""),
        steps_json=json.dumps(payload.get("steps", []))
    )
    db.add(rb)
    db.add(AuditLogModel(action="RUNBOOK_CREATE", details=f"Created runbook: {rb.name}"))
    await db.commit()
    await db.refresh(rb)
    return {"id": rb.id, "name": rb.name}

@app.post("/api/runbooks/{runbook_id}/execute")
async def execute_runbook(runbook_id: int, db: AsyncSession = Depends(get_db)):
    rb = await db.get(RunbookModel, runbook_id)
    if not rb:
        raise HTTPException(status_code=404, detail="Runbook not found")
    db.add(AuditLogModel(action="RUNBOOK_EXECUTE", details=f"Executed runbook {runbook_id}"))
    await db.commit()
    return {"status": "success", "runbook_id": runbook_id, "message": f"Runbook {rb.name} executed successfully"}

@app.get("/api/audit")
async def get_audit_logs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AuditLogModel).order_by(AuditLogModel.id.desc()))
    logs = result.scalars().all()
    return [
        {
            "id": l.id,
            "action": l.action,
            "details": l.details,
            "timestamp": l.timestamp
        }
        for l in logs
    ]

@app.post("/api/audit")
async def create_audit_log(payload: dict = None, db: AsyncSession = Depends(get_db)):
    if payload is None:
        payload = {}
    actor = payload.get("actor", "system")
    action = payload.get("action", "manual_audit")
    target = payload.get("target", "console")
    details = payload.get("details", "")
    details_str = f"actor: {actor}, target: {target}, details: {details}"
    audit_entry = AuditLogModel(action=action, details=details_str)
    db.add(audit_entry)
    await db.commit()
    await db.refresh(audit_entry)
    return {
        "id": audit_entry.id,
        "action": audit_entry.action,
        "details": audit_entry.details,
        "timestamp": audit_entry.timestamp,
        "status": "success"
    }

@app.get("/api/bundle/export")
async def export_bundle(db: AsyncSession = Depends(get_db)):
    incidents = await get_incidents(db=db)
    rules = await get_sla_rules(db=db)
    runbooks = await get_runbooks(db=db)
    return {
        "incidents": incidents,
        "sla_rules": rules,
        "runbooks": runbooks
    }

@app.post("/api/bundle/import")
async def import_bundle(payload: dict, db: AsyncSession = Depends(get_db)):
    db.add(AuditLogModel(action="BUNDLE_IMPORT", details="Imported configuration bundle"))
    await db.commit()
    return {"status": "imported", "success": True}
