"""
SALTI — Structured Agent Language & Tactical Intent classifier.
Uses LangChain + ChatOpenAI with structured output / function calling.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from src.models.schemas import IntentResult, ModeType

# Optional LangChain imports with graceful fallback
try:
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import PydanticOutputParser
except Exception:  # pragma: no cover
    ChatOpenAI = None
    ChatPromptTemplate = None
    PydanticOutputParser = None


INTENT_LABELS = [
    "greeting",
    "question",
    "demo_request",
    "technical_deep_dive",
    "pricing_inquiry",
    "objection",
    "escalation",
    "comparison",
]

SUGGESTED_MODES = [
    "founder",
    "architect",
    "sales_engineer",
    "demonstration",
    "support",
    "red_team",
]


class _ClassifiedIntent(BaseModel):
    """Internal structured-output schema for the LLM."""

    intent: str = Field(
        ...,
        description=(
            "One of: greeting, question, demo_request, technical_deep_dive, "
            "pricing_inquiry, objection, escalation, comparison"
        ),
    )
    confidence: float = Field(..., ge=0.0, le=1.0)
    suggested_mode: str = Field(
        ...,
        description=(
            "One of: founder, architect, sales_engineer, demonstration, support, red_team"
        ),
    )
    entities: Dict[str, Any] = Field(default_factory=dict)


INTENT_PROMPT = """You are SALTI, the Structured Agent Language & Tactical Intent classifier for the Layer8 Operator.

Analyze the user message and classify it into exactly one intent. Extract relevant entities as key-value pairs.

Allowed intents:
- greeting: salutations, introductions, small talk
- question: factual or how-to questions
- demo_request: asking to see a demo, proof of concept, or live walkthrough
- technical_deep_dive: detailed architecture, API, security, or integration discussion
- pricing_inquiry: questions about cost, tiers, quotes, budgets
- objection: concerns, pushback, or hesitation
- escalation: explicit request to speak to a human or escalate
- comparison: asking to compare against competitors or alternatives

Allowed suggested modes:
- founder: high-level vision, strategy, roadmap
- architect: technical design, integration, security
- sales_engineer: pre-sales technical validation
- demonstration: live demo, screen share, POC
- support: troubleshooting, how-to, bug reports
- red_team: adversarial testing, security review

Respond ONLY with the JSON object described below.

User message: {message}
Conversation context: {context}

{format_instructions}
"""


class IntentClassifier:
    """LangChain-based intent classifier with OpenAI structured output."""

    def __init__(
        self,
        model_name: str = "gpt-4o-mini",
        temperature: float = 0.0,
        api_key: Optional[str] = None,
    ) -> None:
        self.model_name = model_name
        self.temperature = temperature
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self._chain: Optional[Any] = None
        self._init_chain()

    def _init_chain(self) -> None:
        if ChatOpenAI is None or ChatPromptTemplate is None or PydanticOutputParser is None:
            return
        if not self.api_key:
            return
        try:
            llm = ChatOpenAI(
                model=self.model_name,
                temperature=self.temperature,
                api_key=self.api_key,
            )
            parser = PydanticOutputParser(pydantic_object=_ClassifiedIntent)
            prompt = ChatPromptTemplate.from_template(
                INTENT_PROMPT,
                partial_variables={"format_instructions": parser.get_format_instructions()},
            )
            self._chain = prompt | llm | parser
        except Exception:
            self._chain = None

    async def classify_intent(
        self, text: str, context: Optional[Dict[str, Any]] = None
    ) -> IntentResult:
        """Classify user text into an ``IntentResult``.

        Falls back to a fast keyword heuristic if the LLM chain is unavailable.
        """
        ctx = context or {}
        if self._chain is not None:
            try:
                result: _ClassifiedIntent = await self._chain.ainvoke(
                    {"message": text, "context": str(ctx)}
                )
                mode = detect_mode_from_intent(result.intent)
                return IntentResult(
                    intent=result.intent,
                    mode=mode,
                    confidence=round(result.confidence, 3),
                    suggested_mode=result.suggested_mode,
                    entities=result.entities,
                    requires_human_review=result.intent in ("escalation", "objection"),
                )
            except Exception:
                pass
        return _keyword_intent_fallback(text)


def detect_mode_from_intent(intent: str) -> ModeType:
    """Map a SALTI intent label to an operational ``ModeType``."""
    mapping: Dict[str, ModeType] = {
        "greeting": ModeType.CHAT,
        "question": ModeType.CHAT,
        "demo_request": ModeType.ACTION,
        "technical_deep_dive": ModeType.CHAT,
        "pricing_inquiry": ModeType.ACTION,
        "objection": ModeType.CHAT,
        "escalation": ModeType.ADMIN,
        "comparison": ModeType.CHAT,
    }
    return mapping.get(intent, ModeType.CHAT)


def _keyword_intent_fallback(message: str) -> IntentResult:
    lower = message.lower()
    intent: str = "question"
    suggested: str = "support"
    confidence = 0.75

    if any(k in lower for k in ("hello", "hi", "hey", "good morning", "good afternoon")):
        intent = "greeting"
        suggested = "founder"
        confidence = 0.92
    elif any(k in lower for k in ("demo", "walkthrough", "show me", "live demo")):
        intent = "demo_request"
        suggested = "demonstration"
        confidence = 0.90
    elif any(k in lower for k in ("price", "cost", "budget", "quote", "pricing", "tier")):
        intent = "pricing_inquiry"
        suggested = "sales_engineer"
        confidence = 0.88
    elif any(k in lower for k in ("architecture", "api", "integration", "security model", "protocol")):
        intent = "technical_deep_dive"
        suggested = "architect"
        confidence = 0.87
    elif any(k in lower for k in ("compare", "versus", "vs", "alternative", "competitor")):
        intent = "comparison"
        suggested = "sales_engineer"
        confidence = 0.85
    elif any(k in lower for k in ("concern", "worried", "not sure", "risk", "objection")):
        intent = "objection"
        suggested = "founder"
        confidence = 0.80
    elif any(k in lower for k in ("human", "agent", "supervisor", "escalate", "manager")):
        intent = "escalation"
        suggested = "support"
        confidence = 0.95

    return IntentResult(
        intent=intent,
        mode=detect_mode_from_intent(intent),
        confidence=confidence,
        suggested_mode=suggested,
        entities={},
        requires_human_review=intent in ("escalation", "objection"),
    )
