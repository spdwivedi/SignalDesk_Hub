import os
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, Text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./signaldesk.db"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

# -----------------------------------------------------------------------------
# Database Setup
# -----------------------------------------------------------------------------
engine = create_async_engine(settings.DATABASE_URL, echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

async def get_db():
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

# -----------------------------------------------------------------------------
# Models / Schemas
# -----------------------------------------------------------------------------
class SLAPolicyCreate(BaseModel):
    name: str = Field(..., description="SLA Policy Name")
    priority: str = Field(..., description="Ticket priority (e.g., Low, Medium, High, Urgent)")
    response_time_minutes: int = Field(..., description="Maximum response time in minutes")
    resolution_time_minutes: int = Field(..., description="Maximum resolution time in minutes")
    is_active: bool = True

class SLAPolicyResponse(SLAPolicyCreate):
    id: int
    created_at: datetime

class SLACalculationRequest(BaseModel):
    priority: str
    created_at: Optional[datetime] = None
    first_responded_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

class SLACalculationResult(BaseModel):
    priority: str
    response_due_at: datetime
    resolution_due_at: datetime
    is_response_breached: bool
    is_resolution_breached: bool
    response_time_remaining_seconds: float
    resolution_time_remaining_seconds: float

# Default SLA Matrix (Minutes) by Priority if DB lookup is unconfigured
DEFAULT_SLA_MATRIX = {
    "urgent": {"response": 15, "resolution": 120},
    "high": {"response": 60, "resolution": 480},
    "medium": {"response": 240, "resolution": 1440},
    "low": {"response": 480, "resolution": 2880},
}

# -----------------------------------------------------------------------------
# Core SLA Engine Functions
# -----------------------------------------------------------------------------
def calculate_due_dates(created_at: datetime, priority: str) -> tuple[datetime, datetime]:
    p_lower = priority.lower()
    targets = DEFAULT_SLA_MATRIX.get(p_lower, DEFAULT_SLA_MATRIX["medium"])
    
    response_due = created_at + timedelta(minutes=targets["response"])
    resolution_due = created_at + timedelta(minutes=targets["resolution"])
    
    return response_due, resolution_due

def evaluate_sla(
    priority: str,
    created_at: Optional[datetime] = None,
    first_responded_at: Optional[datetime] = None,
    resolved_at: Optional[datetime] = None,
    now: Optional[datetime] = None
) -> SLACalculationResult:
    if now is None:
        now = datetime.now(timezone.utc)
    if created_at is None:
        created_at = now
    elif created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    response_due, resolution_due = calculate_due_dates(created_at, priority)

    # Response SLA Evaluation
    if first_responded_at:
        if first_responded_at.tzinfo is None:
            first_responded_at = first_responded_at.replace(tzinfo=timezone.utc)
        is_response_breached = first_responded_at > response_due
        response_remaining = 0.0
    else:
        is_response_breached = now > response_due
        response_remaining = max(0.0, (response_due - now).total_seconds())

    # Resolution SLA Evaluation
    if resolved_at:
        if resolved_at.tzinfo is None:
            resolved_at = resolved_at.replace(tzinfo=timezone.utc)
        is_resolution_breached = resolved_at > resolution_due
        resolution_remaining = 0.0
    else:
        is_resolution_breached = now > resolution_due
        resolution_remaining = max(0.0, (resolution_due - now).total_seconds())

    return SLACalculationResult(
        priority=priority,
        response_due_at=response_due,
        resolution_due_at=resolution_due,
        is_response_breached=is_response_breached,
        is_resolution_breached=is_resolution_breached,
        response_time_remaining_seconds=response_remaining,
        resolution_time_remaining_seconds=resolution_remaining,
    )

# -----------------------------------------------------------------------------
# FastAPI Application
# -----------------------------------------------------------------------------
app = FastAPI(
    title="SignalDesk SLA Engine",
    description="Service Level Agreement calculation engine and API service",
    version="1.0.0"
)

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/sla/evaluate", response_model=SLACalculationResult)
async def evaluate_ticket_sla(request: SLACalculationRequest):
    return evaluate_sla(
        priority=request.priority,
        created_at=request.created_at,
        first_responded_at=request.first_responded_at,
        resolved_at=request.resolved_at
    )

@app.get("/api/sla/targets")
async def get_default_targets():
    return DEFAULT_SLA_MATRIX