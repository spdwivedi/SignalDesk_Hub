from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from datetime import datetime
from app.db import Base

class Incident(Base):
    __tablename__ = 'incidents'
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    severity = Column(String, default='P1')
    service = Column(String, default='')
    sla_minutes = Column(Integer, default=30)
    status = Column(String, default='open')
    created_at = Column(DateTime, default=datetime.utcnow)

class SLARule(Base):
    __tablename__ = 'sla_rules'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    threshold_minutes = Column(Integer, default=15)
    action = Column(String, default='notify')
    enabled = Column(Boolean, default=True)

class Runbook(Base):
    __tablename__ = 'runbooks'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    steps = Column(Text, default='')
    last_status = Column(String, default='idle')

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    id = Column(Integer, primary_key=True, index=True)
    actor = Column(String, default='system')
    action = Column(String, index=True)
    target = Column(String, default='')
    details = Column(Text, default='')
    created_at = Column(DateTime, default=datetime.utcnow)
