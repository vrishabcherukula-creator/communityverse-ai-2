"""
Request/response contracts. This is the single source of truth the React
frontend should type its API client against (e.g. via openapi-typescript
pointed at /openapi.json once the server is running).
"""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

RiskLevel = Literal["low", "mod", "high", "crit"]
PlanStatus = Literal["pending", "approved", "rejected", "implemented"]


# ---------- Auth ----------
class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


# ---------- Zones / Digital Twin ----------
class Zone(BaseModel):
    id: str
    name: str
    population: int
    risk: RiskLevel
    flood_risk: int = Field(ge=0, le=100)
    aqi: int
    response_time_min: float
    open_complaints: int
    lat: Optional[float] = None
    lng: Optional[float] = None


# ---------- Alerts ----------
class Alert(BaseModel):
    id: str
    severity: RiskLevel
    title: str
    source: str
    zone_id: Optional[str] = None
    created_at: datetime


# ---------- Health Score ----------
class HealthScoreBreakdown(BaseModel):
    safety: int
    infrastructure: int
    sustainability: int
    resource_access: int


class HealthScore(BaseModel):
    overall: int
    breakdown: HealthScoreBreakdown
    trend_7d: list[float]


# ---------- Chat / AI Assistant ----------
class ChatRequest(BaseModel):
    session_id: str
    message: str


class ReasoningStep(BaseModel):
    step: str
    detail: str


class ActionPlanSuggestion(BaseModel):
    title: str
    steps: list[str]
    impact_summary: str
    confidence: int = Field(ge=0, le=100)


class ChatResponse(BaseModel):
    reply: str
    reasoning_chain: list[ReasoningStep]
    confidence: int = Field(ge=0, le=100)
    suggested_plan: Optional[ActionPlanSuggestion] = None
    citations: list[str] = []  # which data sources informed this answer


# ---------- Scenario Simulation ----------
class SimulationRequest(BaseModel):
    rainfall_increase_pct: int = Field(0, ge=0, le=200)
    hospital_offline: bool = False
    road_closure: bool = False
    staffing_pct: int = Field(100, ge=20, le=200)
    zone_id: Optional[str] = None


class SimulationTimestep(BaseModel):
    label: str
    baseline_health_score: float
    projected_health_score: float


class SimulationResponse(BaseModel):
    projected_health_score: int
    baseline_health_score: int
    projected_response_time_min: float
    residents_at_elevated_risk: int
    zones_entering_critical: int
    resource_utilization_pct: int
    timeline: list[SimulationTimestep]
    ai_narrative: str  # Gemini-generated plain-language summary of the projection


# ---------- Action Plans ----------
class ActionPlanOut(BaseModel):
    id: int
    title: str
    zone_id: str
    status: PlanStatus
    impact_summary: str
    steps: list[str]
    reasoning: str
    confidence: int
    created_at: datetime


class ActionPlanDecision(BaseModel):
    decision: Literal["approve", "reject", "modify"]
    modified_steps: Optional[list[str]] = None


# ---------- Reports ----------
class Complaint(BaseModel):
    id: str
    category: str
    zone_id: str
    priority: RiskLevel
    status: str
    age_hours: int
