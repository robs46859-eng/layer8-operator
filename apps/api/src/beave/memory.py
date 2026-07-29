"""
BEAVE — Behavioral Engagement & Adaptive Vector Engine memory layer.
Async SQLAlchemy ORM with session, memory, interaction, and commitment tracking.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Text,
    Boolean,
    ForeignKey,
    select,
    update,
)
from sqlalchemy.orm import declarative_base

try:
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
except Exception:  # pragma: no cover
    create_async_engine = None
    AsyncSession = None
    async_sessionmaker = None

Base = declarative_base()


class SessionRecord(Base):
    __tablename__ = "beave_sessions"

    id = Column(Integer, primary_key=True)
    session_id = Column(String, unique=True, nullable=False, index=True)
    user_id = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    next_approved_action = Column(String, nullable=True)
    conversation_state = Column(Text, nullable=True)


class MemoryRecord(Base):
    __tablename__ = "beave_memory"

    id = Column(Integer, primary_key=True)
    session_id = Column(
        String,
        ForeignKey("beave_sessions.session_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = Column(String, nullable=False)
    key = Column(String, nullable=False)
    value = Column(Text, nullable=False)
    category = Column(String, nullable=True)
    confidence = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)


class InteractionRecord(Base):
    __tablename__ = "beave_interactions"

    id = Column(Integer, primary_key=True)
    session_id = Column(
        String,
        ForeignKey("beave_sessions.session_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_message = Column(Text, nullable=False)
    assistant_message = Column(Text, nullable=False)
    intent = Column(String, nullable=True)
    risk_score = Column(Float, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    metadata_json = Column(Text, nullable=True)


class CommitmentRecord(Base):
    __tablename__ = "beave_commitments"

    id = Column(Integer, primary_key=True)
    session_id = Column(
        String,
        ForeignKey("beave_sessions.session_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    extracted_at = Column(DateTime, default=datetime.utcnow)
    fulfilled = Column(Boolean, default=False)


class BEAVEMemory:
    """
    Async memory manager for sessions, operational memory, interactions,
    commitments, and conversation-state learning cycles.
    """

    def __init__(self, database_url: str = "sqlite+aiosqlite:///./beave.db") -> None:
        if create_async_engine is None:
            raise RuntimeError("sqlalchemy[asyncio] is required for BEAVEMemory")
        self.engine = create_async_engine(database_url, echo=False, future=True)
        self.async_session = async_sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )

    async def create_tables(self) -> None:
        """Create all BEAVE tables if they do not exist."""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def create_session(
        self, user_id: str, session_id: Optional[str] = None
    ) -> str:
        """Initialize a new session record."""
        sid = session_id or str(uuid.uuid4())
        async with self.async_session() as s:
            rec = SessionRecord(
                session_id=sid,
                user_id=user_id,
                conversation_state=json.dumps({}),
            )
            s.add(rec)
            await s.commit()
        return sid

    async def get_memory(
        self, session_id: str, key: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve memory entries for a session, optionally filtered by key."""
        async with self.async_session() as s:
            stmt = select(MemoryRecord).where(MemoryRecord.session_id == session_id)
            if key:
                stmt = stmt.where(MemoryRecord.key == key)
            result = await s.execute(stmt)
            rows = result.scalars().all()
            return [
                {
                    "id": r.id,
                    "session_id": r.session_id,
                    "user_id": r.user_id,
                    "key": r.key,
                    "value": r.value,
                    "category": r.category,
                    "confidence": r.confidence,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                    "updated_at": r.updated_at.isoformat() if r.updated_at else None,
                    "expires_at": r.expires_at.isoformat() if r.expires_at else None,
                }
                for r in rows
            ]

    async def update_memory(
        self,
        session_id: str,
        user_id: str,
        key: str,
        value: str,
        category: Optional[str] = None,
        confidence: float = 1.0,
        ttl_hours: Optional[int] = None,
    ) -> None:
        """Upsert a memory key for a session."""
        async with self.async_session() as s:
            stmt = select(MemoryRecord).where(
                MemoryRecord.session_id == session_id, MemoryRecord.key == key
            )
            result = await s.execute(stmt)
            row = result.scalar_one_or_none()
            expires = datetime.utcnow() + timedelta(hours=ttl_hours) if ttl_hours else None
            if row:
                row.value = value
                row.category = category
                row.confidence = confidence
                row.updated_at = datetime.utcnow()
                row.expires_at = expires
            else:
                row = MemoryRecord(
                    session_id=session_id,
                    user_id=user_id,
                    key=key,
                    value=value,
                    category=category,
                    confidence=confidence,
                    expires_at=expires,
                )
                s.add(row)
            await s.commit()

    async def record_interaction(
        self,
        session_id: str,
        user_message: str,
        assistant_message: str,
        intent: Optional[str] = None,
        risk_score: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Persist a user-assistant interaction turn."""
        async with self.async_session() as s:
            rec = InteractionRecord(
                session_id=session_id,
                user_message=user_message,
                assistant_message=assistant_message,
                intent=intent,
                risk_score=risk_score,
                metadata_json=json.dumps(metadata or {}),
            )
            s.add(rec)
            # Touch session updated_at
            stmt = (
                update(SessionRecord)
                .where(SessionRecord.session_id == session_id)
                .values(updated_at=datetime.utcnow())
            )
            await s.execute(stmt)
            await s.commit()

    async def record_commitment(
        self, session_id: str, commitment_type: str, description: str
    ) -> None:
        """Record an extracted commitment (e.g., financial, legal, scheduling)."""
        async with self.async_session() as s:
            rec = CommitmentRecord(
                session_id=session_id,
                type=commitment_type,
                description=description,
            )
            s.add(rec)
            await s.commit()

    async def get_questions_answered(self, session_id: str) -> int:
        """Count how many interaction turns have been recorded for a session."""
        async with self.async_session() as s:
            stmt = select(InteractionRecord).where(
                InteractionRecord.session_id == session_id
            )
            result = await s.execute(stmt)
            return len(result.scalars().all())

    async def analyze_interaction(
        self, session_id: str, current_intent: str, risk_score: float
    ) -> Optional[str]:
        """
        Learning-cycle step: inspect conversation state and update
        ``next_approved_action`` based on intent + risk heuristics.
        """
        async with self.async_session() as s:
            stmt = select(SessionRecord).where(SessionRecord.session_id == session_id)
            result = await s.execute(stmt)
            session = result.scalar_one_or_none()
            if not session:
                return None

            state: Dict[str, Any] = json.loads(session.conversation_state or "{}")
            interactions = state.get("interaction_count", 0) + 1
            state["interaction_count"] = interactions
            state["last_intent"] = current_intent
            state["last_risk_score"] = risk_score

            if risk_score > 0.6 or current_intent in ("escalation", "objection"):
                next_action = "human_handoff"
            elif current_intent in ("demo_request", "technical_deep_dive"):
                next_action = "schedule_demo"
            elif current_intent == "pricing_inquiry":
                next_action = "provide_pricing"
            elif current_intent == "comparison":
                next_action = "send_comparison_sheet"
            else:
                next_action = "continue_conversation"

            session.next_approved_action = next_action
            session.conversation_state = json.dumps(state)
            await s.commit()
            return next_action
