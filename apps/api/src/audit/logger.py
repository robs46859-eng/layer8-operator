"""
Audit — structured event logging to stdout (JSON) and Redis streams.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from typing import Any, Dict, Optional

from src.models.schemas import AuditEvent

try:
    import redis.asyncio as redis
except Exception:  # pragma: no cover
    redis = None


class AuditLogger:
    """
    Writes ``AuditEvent`` records to structured stdout and an optional
    Redis Stream for downstream observability.
    """

    def __init__(
        self,
        redis_url: Optional[str] = None,
        stream_key: str = "layer8:audit",
    ) -> None:
        self.stream_key = stream_key
        self._redis: Optional[Any] = None
        if redis is not None and redis_url:
            try:
                self._redis = redis.from_url(redis_url, decode_responses=True)
            except Exception:
                self._redis = None

    async def emit(self, event: AuditEvent) -> None:
        """Serialize ``event`` to stdout and, if connected, Redis Stream."""
        payload = json.dumps(
            event.model_dump(mode="json"),
            default=str,
            separators=(",", ":"),
        )
        print(payload, flush=True)
        if self._redis is not None:
            try:
                await self._redis.xadd(self.stream_key, {"data": payload})
            except Exception:
                pass

    async def emit_from_dict(
        self,
        event_type: str,
        user_id: str,
        session_id: str,
        **kwargs: Any,
    ) -> AuditEvent:
        """Convenience factory that builds an ``AuditEvent`` and emits it."""
        event = AuditEvent(
            event_type=event_type,
            user_id=user_id,
            session_id=session_id,
            **kwargs,
        )
        await self.emit(event)
        return event

    def compact_briefing(self, event: AuditEvent) -> str:
        """Format a one-line escalation briefing from an audit event."""
        ts = (
            event.timestamp.isoformat()
            if isinstance(event.timestamp, datetime)
            else str(event.timestamp)
        )
        risk = (
            f"risk={event.risk_score:.2f}"
            if event.risk_score is not None
            else "risk=N/A"
        )
        mode = event.mode or "N/A"
        decision = event.decision or "N/A"
        meta = json.dumps(event.metadata, default=str) if event.metadata else "{}"
        return (
            f"[ESCALATION] {event.event_type} | {ts} | user={event.user_id} | "
            f"session={event.session_id} | mode={mode} | {risk} | "
            f"decision={decision} | meta={meta}"
        )
