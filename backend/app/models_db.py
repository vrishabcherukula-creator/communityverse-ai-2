"""
Persistent tables. Kept intentionally small for the hackathon: users +
action plans + chat history. Live telemetry (zones, alerts, complaints)
stays in `app/data/mock_data.py` for now and is designed to be swapped for
real ingestion pipelines (Kafka/PubSub -> Postgres/Timescale) post-hackathon
without changing the API contract in `app/schemas.py`.
"""
from datetime import datetime

from sqlalchemy import String, Integer, DateTime, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(50), default="viewer")  # viewer | operator | admin
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ActionPlan(Base):
    __tablename__ = "action_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    zone_id: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(50), default="pending")  # pending|approved|rejected|implemented
    impact_summary: Mapped[str] = mapped_column(String(500))
    steps: Mapped[list] = mapped_column(JSON)  # list[str]
    reasoning: Mapped[str] = mapped_column(Text)  # explainable-AI chain, stored verbatim from Gemini
    confidence: Mapped[int] = mapped_column(Integer)  # 0-100
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    decided_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[str] = mapped_column(String(100), index=True)
    role: Mapped[str] = mapped_column(String(20))  # user | ai
    content: Mapped[str] = mapped_column(Text)
    action_plan_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
