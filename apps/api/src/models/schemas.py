from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Literal, Optional
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ConfigDict


class AuthorityLevel(str, Enum):
    NONE = "none"
    USER = "user"
    ADMIN = "admin"
    SYSTEM = "system"


class ModeType(str, Enum):
    CHAT = "chat"
    ACTION = "action"
    ADMIN = "admin"
    ERROR = "error"


class ConfidenceLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChatRequest(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid4()))
    user_id: str
    messages: List[ChatMessage]
    context: Optional[Dict[str, Any]] = None


class IntentResult(BaseModel):
    intent: str
    mode: ModeType
    confidence: float = Field(ge=0.0, le=1.0)
    suggested_mode: Optional[str] = None
    entities: Dict[str, Any] = Field(default_factory=dict)
    requires_human_review: bool = False


class RiskAssessment(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    factors: List[str] = Field(default_factory=list)
    authority_required: AuthorityLevel = AuthorityLevel.USER
    requires_human_review: bool = False
    explanation: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    message: ChatMessage
    intent: Optional[IntentResult] = None
    risk: Optional[RiskAssessment] = None
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    took_ms: int


class AuditEvent(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    event_id: UUID = Field(default_factory=uuid4)
    event_type: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user_id: str
    session_id: str
    intent: Optional[str] = None
    risk_score: Optional[float] = None
    mode: Optional[str] = None
    authority_level: str = "user"
    decision: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class OperationalMemory(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[int] = None
    session_id: str
    user_id: str
    key: str
    value: str
    category: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None


class MemoryQuery(BaseModel):
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    category: Optional[str] = None
    key_prefix: Optional[str] = None
    min_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    limit: int = Field(default=20, ge=1, le=1000)
