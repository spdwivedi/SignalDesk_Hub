import os
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import text, select, func
from app.db import get_db, Base
from app.models import Incident, SLARule, Runbook, AuditLog

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.execute(text('PRAGMA journal_mode=WAL;'))
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite+aiosqlite:///./signaldesk.db')
engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

app = FastAPI(title='SignalDesk Hub', lifespan=lifespan)

@app.get('/api/health')
async def health_check():
    return {'status': 'ok', 'db': 'WAL'}

@app.get('/api/summary')
async def get_summary(db: AsyncSession = Depends(get_db)):
    incidents = (await db.execute(select(func.count(Incident.id)))).scalar()
    sla = (await db.execute(select(func.count(SLARule.id)))).scalar()
    runbooks = (await db.execute(select(func.count(Runbook.id)))).scalar()
    audit = (await db.execute(select(func.count(AuditLog.id)))).scalar()
    return {'open_incidents': incidents, 'sla_breaches': sla, 'runbooks': runbooks, 'audit_events': audit}

@app.get('/api/incidents')
async def get_incidents(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Incident))
    return res.scalars().all()

@app.post('/api/incidents')
async def create_incident(data: dict, db: AsyncSession = Depends(get_db)):
    inc = Incident(**data)
    db.add(inc)
    await db.commit()
    return inc

@app.patch('/api/incidents/{id}/ack')
async def ack_incident(id: int, db: AsyncSession = Depends(get_db)):
    inc = await db.get(Incident, id)
    if not inc:
        raise HTTPException(status_code=404, detail='Incident not found')
    inc.status = 'acknowledged'
    await db.commit()
    return inc

@app.patch('/api/incidents/{id}/resolve')
async def resolve_incident(id: int, db: AsyncSession = Depends(get_db)):
    inc = await db.get(Incident, id)
    if not inc:
        raise HTTPException(status_code=404, detail='Incident not found')
    inc.status = 'resolved'
    await db.commit()
    return inc

@app.patch('/api/incidents/{id}/escalate')
async def escalate_incident(id: int, db: AsyncSession = Depends(get_db)):
    inc = await db.get(Incident, id)
    if not inc:
        raise HTTPException(status_code=404, detail='Incident not found')
    inc.status = 'escalated'
    await db.commit()
    return inc

@app.get('/api/sla/rules')
async def get_sla_rules(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(SLARule))
    return res.scalars().all()

@app.post('/api/sla/rules')
async def create_sla_rule(data: dict, db: AsyncSession = Depends(get_db)):
    rule = SLARule(**data)
    db.add(rule)
    await db.commit()
    return rule

@app.post('/api/sla/evaluate')
async def evaluate_sla(db: AsyncSession = Depends(get_db)):
    incidents = (await db.execute(select(Incident))).scalars().all()
    rules = (await db.execute(select(SLARule).where(SLARule.enabled == True))).scalars().all()
    now = datetime.utcnow()
    breaches = []
    for inc in incidents:
        if inc.status == 'resolved':
            continue
        elapsed = (now - inc.created_at).total_seconds() / 60.0 if inc.created_at else 0.0
        for rule in rules:
            if elapsed >= rule.threshold_minutes or inc.sla_minutes <= rule.threshold_minutes:
                breaches.append({'incident_id': inc.id, 'rule_id': rule.id, 'action': rule.action})
    return {'evaluated': len(incidents), 'rules_checked': len(rules), 'breaches': breaches}

@app.get('/api/runbooks')
async def get_runbooks(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Runbook))
    return res.scalars().all()

@app.post('/api/runbooks')
async def create_runbook(data: dict, db: AsyncSession = Depends(get_db)):
    rb = Runbook(**data)
    db.add(rb)
    await db.commit()
    return rb

@app.post('/api/runbooks/{id}/execute')
async def execute_runbook(id: int, db: AsyncSession = Depends(get_db)):
    rb = await db.get(Runbook, id)
    if not rb:
        raise HTTPException(status_code=404, detail='Runbook not found')
    rb.last_status = 'executed'
    await db.commit()
    return rb

@app.get('/api/audit')
async def get_audit(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(AuditLog))
    return res.scalars().all()

@app.post('/api/audit')
async def create_audit(data: dict, db: AsyncSession = Depends(get_db)):
    log = AuditLog(
        actor=data.get('actor', 'system'),
        action=data.get('action', 'event'),
        target=data.get('target', ''),
        details=data.get('details', ''),
    )
    db.add(log)
    await db.commit()
    return log

@app.get('/api/bundle/export')
async def export_bundle(db: AsyncSession = Depends(get_db)):
    incidents = (await db.execute(select(Incident))).scalars().all()
    sla_rules = (await db.execute(select(SLARule))).scalars().all()
    runbooks = (await db.execute(select(Runbook))).scalars().all()
    audit_logs = (await db.execute(select(AuditLog))).scalars().all()
    return {
        'incidents': [
            {
                'id': i.id,
                'title': i.title,
                'severity': i.severity,
                'service': i.service,
                'sla_minutes': i.sla_minutes,
                'status': i.status,
                'created_at': i.created_at.isoformat() if i.created_at else None,
            }
            for i in incidents
        ],
        'sla_rules': [
            {
                'id': r.id,
                'name': r.name,
                'threshold_minutes': r.threshold_minutes,
                'action': r.action,
                'enabled': r.enabled,
            }
            for r in sla_rules
        ],
        'runbooks': [
            {
                'id': rb.id,
                'name': rb.name,
                'steps': rb.steps,
                'last_status': rb.last_status,
            }
            for rb in runbooks
        ],
        'audit_logs': [
            {
                'id': a.id,
                'actor': a.actor,
                'action': a.action,
                'target': a.target,
                'details': a.details,
                'created_at': a.created_at.isoformat() if a.created_at else None,
            }
            for a in audit_logs
        ],
    }

@app.post('/api/bundle/import')
async def import_bundle(data: dict, db: AsyncSession = Depends(get_db)):
    counts = {'incidents': 0, 'sla_rules': 0, 'runbooks': 0, 'audit_logs': 0}
    for item in data.get('incidents', []):
        fields = {k: v for k, v in item.items() if k in ('title', 'severity', 'service', 'sla_minutes', 'status')}
        db.add(Incident(**fields))
        counts['incidents'] += 1
    for item in data.get('sla_rules', []):
        fields = {k: v for k, v in item.items() if k in ('name', 'threshold_minutes', 'action', 'enabled')}
        db.add(SLARule(**fields))
        counts['sla_rules'] += 1
    for item in data.get('runbooks', []):
        fields = {k: v for k, v in item.items() if k in ('name', 'steps', 'last_status')}
        db.add(Runbook(**fields))
        counts['runbooks'] += 1
    for item in data.get('audit_logs', []):
        fields = {k: v for k, v in item.items() if k in ('actor', 'action', 'target', 'details')}
        db.add(AuditLog(**fields))
        counts['audit_logs'] += 1
    await db.commit()
    return {'status': 'imported', 'counts': counts}

if os.path.exists('static'):
    app.mount('/static', StaticFiles(directory='static'), name='static')

@app.get('/')
async def root(): return FileResponse('static/index.html')