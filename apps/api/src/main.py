"""
Layer8 Operator API — FastAPI application with WebSocket support.
Wires together Gateway, SALTI, Arkham, BEAVE, and Audit.
"""
from __future__ import annotations

import asyncio
import os
import time
import uuid
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Any, Dict, List, Optional

from fastapi import (
    FastAPI,
    Request,
    WebSocket,
    WebSocketDisconnect,
    Depends,
    HTTPException,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.routers import chat as chat_router, audit as audit_router, knowledge as knowledge_router
from src.models.schemas import (
    ChatRequest,
    ChatResponse,
    ChatMessage,
    IntentResult,
    RiskAssessment,
    AuditEvent,
    AuthorityLevel,
)
from src.layer8.gateway import GatewayMiddleware, RequestContext, get_request_context
from src.salti.intent import IntentClassifier, detect_mode_from_intent
from src.arkham.policy import PolicyEngine, check_permission
from src.beave.memory import BEAVEMemory
from src.audit.logger import AuditLogger

# Global service handles (populated during lifespan)
beave_memory: BEAVEMemory
audit_logger: AuditLogger
intent_classifier: IntentClassifier
policy_engine: PolicyEngine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    global beave_memory, audit_logger, intent_classifier, policy_engine

    db_url = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./layer8.db")
    beave_memory = BEAVEMemory(database_url=db_url)
    await beave_memory.create_tables()

    audit_logger = AuditLogger(redis_url=os.getenv("REDIS_URL"))
    intent_classifier = IntentClassifier()
    policy_engine = PolicyEngine()

    yield


app = FastAPI(
    title="Layer8 Operator API",
    description="Backend API for the Layer8 AI Agent Operator.",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    GatewayMiddleware,
    rate_limit=int(os.getenv("RATE_LIMIT", "60")),
    window_seconds=int(os.getenv("RATE_WINDOW", "60")),
    redis_url=os.getenv("REDIS_URL"),
    clerk_issuer=os.getenv("CLERK_ISSUER"),
    clerk_secret=os.getenv("CLERK_JWT_SECRET"),
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next) -> JSONResponse:
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.get("/health", tags=["health"])
async def health_check() -> dict:
    return {"status": "ok", "service": "layer8-api", "version": "0.2.0"}


async def _retrieve_knowledge(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    return []


async def _plan_response(
    request: ChatRequest, intent: IntentResult, sources: List[Dict[str, Any]]
) -> str:
    replies = {
        "greeting": "Hello! I'm your Layer8 Operator. How can I help today?",
        "question": "That's a great question. Let me look into that for you.",
        "demo_request": "I'd be happy to schedule a demo. What time works best for you?",
        "technical_deep_dive": "Let's dive into the architecture. Which component would you like to explore first?",
        "pricing_inquiry": "I can provide a tailored quote. Could you share expected usage volume?",
        "objection": "I understand your concern. Let me address that directly.",
        "escalation": "I'm connecting you with a human specialist now. One moment.",
        "comparison": "Here's a detailed comparison of Layer8 versus the alternatives you mentioned.",
    }
    return replies.get(intent.intent, "I'm here to help. What would you like to do next?")


def _check_tool_auth(risk: RiskAssessment, ctx: RequestContext) -> Dict[str, Any]:
    user_auth = (
        AuthorityLevel(ctx.authority_level)
        if ctx.authority_level in [e.value for e in AuthorityLevel]
        else AuthorityLevel.USER
    )
    granted = check_permission(user_auth, risk.authority_required)
    return {
        "granted": granted,
        "user_authority": ctx.authority_level,
        "required_authority": risk.authority_required.value,
    }


@app.post("/chat", response_model=ChatResponse, tags=["chat"])
async def chat_endpoint(
    req: ChatRequest, ctx: RequestContext = Depends(get_request_context)
) -> ChatResponse:
    start = time.perf_counter()

    user_msg = ""
    for m in reversed(req.messages):
        if m.role == "user":
            user_msg = m.content
            break

    intent = await intent_classifier.classify_intent(user_msg, req.context or {})
    sources = await _retrieve_knowledge(user_msg)
    assistant_content = await _plan_response(req, intent, sources)
    risk = policy_engine.evaluate(req, ctx, intent, sources)
    tool_auth = _check_tool_auth(risk, ctx)

    if not tool_auth["granted"] or risk.requires_human_review:
        assistant_content = (
            "This request requires additional review. "
            "A team member will follow up shortly."
        )

    took_ms = int((time.perf_counter() - start) * 1000)
    response_message = ChatMessage(role="assistant", content=assistant_content)
    resp = ChatResponse(
        session_id=req.session_id,
        message=response_message,
        intent=intent,
        risk=risk,
        sources=sources,
        took_ms=took_ms,
    )

    await beave_memory.record_interaction(
        session_id=req.session_id,
        user_message=user_msg,
        assistant_message=assistant_content,
        intent=intent.intent,
        risk_score=risk.score,
        metadata={"tool_auth": tool_auth, "sources": len(sources)},
    )
    await beave_memory.analyze_interaction(req.session_id, intent.intent, risk.score)

    await audit_logger.emit_from_dict(
        event_type="chat_response",
        user_id=ctx.user_id,
        session_id=req.session_id,
        intent=intent.intent,
        risk_score=risk.score,
        mode=intent.mode.value if intent.mode else None,
        authority_level=ctx.authority_level,
        decision="allow" if not risk.requires_human_review else "review_required",
        metadata={
            "took_ms": took_ms,
            "sources_count": len(sources),
            "tool_auth": tool_auth,
            "request_id": ctx.request_id,
        },
    )

    return resp


async def _stream_words(text: str, websocket: WebSocket, delay: float = 0.02) -> None:
    words = text.split(" ")
    for i, word in enumerate(words):
        prefix = " " if i > 0 else ""
        await websocket.send_json({"type": "chunk", "content": prefix + word})
        await asyncio.sleep(delay)


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            req = ChatRequest(**data)

            # Build context from query params (WS lacks HTTP headers in standard FastAPI)
            user_id = websocket.query_params.get("user_id", "anonymous")
            session_id = websocket.query_params.get("session_id", req.session_id)
            authority = websocket.query_params.get("authority", "user")
            mode = websocket.query_params.get("mode", "chat")
            request_id = str(uuid.uuid4())
            ctx = RequestContext(
                user_id=user_id,
                session_id=session_id,
                authority_level=authority,
                mode=mode,
                request_id=request_id,
            )

            user_msg = ""
            for m in reversed(req.messages):
                if m.role == "user":
                    user_msg = m.content
                    break

            await websocket.send_json({"type": "status", "stage": "classifying"})
            intent = await intent_classifier.classify_intent(user_msg, req.context or {})
            await websocket.send_json({"type": "intent", "data": intent.model_dump()})

            await websocket.send_json({"type": "status", "stage": "retrieving"})
            sources = await _retrieve_knowledge(user_msg)

            await websocket.send_json({"type": "status", "stage": "planning"})
            assistant_content = await _plan_response(req, intent, sources)

            await websocket.send_json({"type": "status", "stage": "reviewing"})
            risk = policy_engine.evaluate(req, ctx, intent, sources)
            await websocket.send_json({"type": "risk", "data": risk.model_dump()})

            tool_auth = _check_tool_auth(risk, ctx)
            if not tool_auth["granted"] or risk.requires_human_review:
                assistant_content = (
                    "This request requires additional review. "
                    "A team member will follow up shortly."
                )

            await websocket.send_json({"type": "status", "stage": "responding"})
            await _stream_words(assistant_content, websocket)

            await websocket.send_json({"type": "done", "content": assistant_content})

            # BEAVE + Audit
            await beave_memory.record_interaction(
                session_id=session_id,
                user_message=user_msg,
                assistant_message=assistant_content,
                intent=intent.intent,
                risk_score=risk.score,
                metadata={"tool_auth": tool_auth, "sources": len(sources)},
            )
            await beave_memory.analyze_interaction(session_id, intent.intent, risk.score)

            await audit_logger.emit_from_dict(
                event_type="ws_chat_response",
                user_id=user_id,
                session_id=session_id,
                intent=intent.intent,
                risk_score=risk.score,
                mode=intent.mode.value if intent.mode else None,
                authority_level=authority,
                decision="allow" if not risk.requires_human_review else "review_required",
                metadata={
                    "request_id": request_id,
                    "sources_count": len(sources),
                    "tool_auth": tool_auth,
                },
            )
    except WebSocketDisconnect:
        pass
    except Exception as exc:
        try:
            await websocket.send_json({"type": "error", "detail": str(exc)})
        except Exception:
            pass
        finally:
            await websocket.close()


app.include_router(chat_router.router, prefix="/chat", tags=["chat"])
app.include_router(audit_router.router, prefix="/audit", tags=["audit"])
app.include_router(knowledge_router.router, prefix="/knowledge", tags=["knowledge"])
