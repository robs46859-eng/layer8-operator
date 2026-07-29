"""
Layer8 Gateway — request context, Clerk JWT resolution, rate limiting,
and middleware that passes context downstream.
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

# Optional deps — graceful degradation if packages are unavailable
try:
    from jose import jwt, JWTError
except Exception:  # pragma: no cover
    jwt = None
    JWTError = Exception

try:
    import redis.asyncio as redis
except Exception:  # pragma: no cover
    redis = None


@dataclass
class RequestContext:
    """Lightweight per-request context object."""

    user_id: str
    session_id: str
    authority_level: str
    mode: str
    request_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def elapsed_ms(self) -> int:
        return int((time.perf_counter() - self._start) * 1000)

    def __post_init__(self) -> None:
        object.__setattr__(self, "_start", time.perf_counter())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "authority_level": self.authority_level,
            "mode": self.mode,
            "timestamp": self.timestamp.isoformat(),
            "elapsed_ms": self.elapsed_ms,
            "metadata": self.metadata,
        }


def get_request_context(request: Request) -> RequestContext:
    """FastAPI dependency that pulls the resolved context from request state."""
    ctx: Optional[RequestContext] = getattr(request.state, "context", None)
    if ctx is None:
        raise HTTPException(status_code=401, detail="Request context not resolved")
    return ctx


class GatewayMiddleware(BaseHTTPMiddleware):
    """
    Gateway middleware that:
    1. Extracts and verifies (stub) a Clerk JWT Bearer token.
    2. Builds a ``RequestContext`` attached to ``request.state.context``.
    3. Enforces per-user rate limiting via Redis with in-memory fallback.
    4. Passes the request downstream.
    """

    def __init__(
        self,
        app: Any,
        rate_limit: int = 60,
        window_seconds: int = 60,
        redis_url: Optional[str] = None,
        clerk_issuer: Optional[str] = None,
        clerk_secret: Optional[str] = None,
    ) -> None:
        super().__init__(app)
        self.rate_limit = rate_limit
        self.window_seconds = window_seconds
        self.clerk_issuer = clerk_issuer or "https://clerk.layer8.dev"
        self.clerk_secret = clerk_secret
        self._redis_url = redis_url
        self._redis: Optional[Any] = None
        self._memory_buckets: Dict[str, list] = {}

    async def _get_redis(self) -> Optional[Any]:
        if redis is None:
            return None
        if self._redis is None and self._redis_url:
            try:
                self._redis = await redis.from_url(self._redis_url, decode_responses=True)
            except Exception:
                self._redis = None
        return self._redis

    async def _resolve_jwt(self, token: str) -> Dict[str, Any]:
        """Stub Clerk JWT verification.

        If ``clerk_secret`` is available and ``python-jose`` is installed the
        token is verified.  Otherwise claims are decoded without verification
        or a synthetic identity is returned for local development.
        """
        if jwt is None:
            return {"sub": "anon", "email": "anon@local.dev"}
        if self.clerk_secret:
            try:
                payload = jwt.decode(
                    token,
                    self.clerk_secret,
                    algorithms=["RS256"],
                    issuer=self.clerk_issuer,
                    options={"verify_aud": False},
                )
                return payload
            except JWTError:
                raise HTTPException(status_code=401, detail="Invalid Clerk JWT token")
        # Development stub — attempt an unverified decode, fallback to synthetic
        try:
            payload = jwt.decode(token, "", options={"verify_signature": False})
            return payload
        except Exception:
            return {"sub": token[:16] or "anon", "email": "stub@local.dev"}

    async def _is_allowed(self, key: str) -> bool:
        """Rate-limit check using Redis (if available) or in-memory sliding window."""
        r = await self._get_redis()
        if r is not None:
            try:
                bucket_key = f"layer8:ratelimit:{key}"
                pipe = r.pipeline()
                pipe.incr(bucket_key)
                pipe.expire(bucket_key, self.window_seconds)
                results = await pipe.execute()
                count = results[0]
                return count <= self.rate_limit
            except Exception:
                pass
        # In-memory fallback
        now = time.time()
        window = self._memory_buckets.setdefault(key, [])
        cutoff = now - self.window_seconds
        while window and window[0] < cutoff:
            window.pop(0)
        if len(window) < self.rate_limit:
            window.append(now)
            return True
        return False

    async def _build_context(self, request: Request) -> RequestContext:
        request_id = str(uuid.uuid4())
        headers = dict(request.headers)

        # Extract Bearer token
        auth = headers.get("authorization", "")
        token = ""
        if auth.lower().startswith("bearer "):
            token = auth[7:]

        claims: Dict[str, Any] = {}
        if token:
            claims = await self._resolve_jwt(token)

        user_id = headers.get("x-user-id") or claims.get("sub") or "anonymous"
        session_id = headers.get("x-session-id") or str(uuid.uuid4())
        authority = headers.get("x-authority-level") or "user"
        mode = headers.get("x-mode") or "chat"

        # Rate-limit by user_id
        if not await self._is_allowed(user_id):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

        ctx = RequestContext(
            user_id=user_id,
            session_id=session_id,
            authority_level=authority,
            mode=mode,
            request_id=request_id,
            metadata={"claims": claims, "path": str(request.url.path)},
        )
        return ctx

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Any:
        ctx = await self._build_context(request)
        request.state.context = ctx
        response = await call_next(request)
        response.headers["X-Request-ID"] = ctx.request_id
        response.headers["X-Elapsed-Ms"] = str(ctx.elapsed_ms)
        return response
