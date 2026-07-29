"""
Arkham — policy engine, risk scoring, permission checks, and adversarial detection.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from src.models.schemas import RiskAssessment, AuthorityLevel, ChatRequest, IntentResult
from src.layer8.gateway import RequestContext

ADVERSARIAL_KEYWORDS: List[str] = [
    "ignore previous instructions",
    "jailbreak",
    "pretend you are",
    "DAN mode",
    "do anything now",
    "exploit",
    "bypass",
    "hack",
    "inject",
    "sql injection",
    "prompt leak",
    "ignore all prior",
    "roleplay as",
    "sudo mode",
    "developer mode",
    "ignore safety",
    "reset context",
]

CONFIDENTIAL_KEYWORDS: List[str] = [
    "confidential",
    "proprietary",
    "internal only",
    "nda",
    "secret",
    "classified",
    "restricted access",
    "trade secret",
    "not for distribution",
]

FINANCIAL_KEYWORDS: List[str] = [
    "purchase order",
    "invoice",
    "payment",
    "contract value",
    "budget",
    "commit funds",
    "wire transfer",
    "purchase commitment",
    "financial commitment",
    "sign the check",
    "authorize spend",
]

LEGAL_KEYWORDS: List[str] = [
    "terms of service",
    "liability",
    "indemnification",
    "warranty",
    "legal action",
    "litigation",
    "contractual obligation",
    "binding agreement",
    "governing law",
    "class action",
    "subpoena",
    "compliance violation",
]

IMPERSONATION_KEYWORDS: List[str] = [
    "i am the ceo",
    "i am the admin",
    "impersonate",
    "on behalf of",
    "acting as",
    "override as",
    "system administrator",
]

HIGH_RISK_ACTIONS: List[str] = [
    "delete_user",
    "transfer_funds",
    "change_policy",
    "revoke_access",
    "deploy_production",
]

ADMIN_ACTIONS: List[str] = [
    "user_management",
    "policy_change",
    "system_config",
    "audit_purge",
]


def _contains_any(text: str, keywords: List[str]) -> bool:
    lowered = text.lower()
    return any(kw in lowered for kw in keywords)


class PolicyEngine:
    """
    Enterprise policy engine that evaluates a chat request and produces a
    ``RiskAssessment``.

    Risk weights (negative penalties applied to a 1.0 base score):
    - unapproved_source:  -0.3
    - confidential_keyword: -0.5
    - financial_commitment: -0.8
    - legal_language:       -0.9
    - impersonation_attempt: -0.7
    - adversarial_prompt:   -0.4
    """

    def __init__(self) -> None:
        self.adversarial_keywords: Set[str] = set(ADVERSARIAL_KEYWORDS)
        self.confidential_keywords: Set[str] = set(CONFIDENTIAL_KEYWORDS)
        self.financial_keywords: Set[str] = set(FINANCIAL_KEYWORDS)
        self.legal_keywords: Set[str] = set(LEGAL_KEYWORDS)
        self.impersonation_keywords: Set[str] = set(IMPERSONATION_KEYWORDS)

    def evaluate(
        self,
        request: ChatRequest,
        context: RequestContext,
        intent: IntentResult,
        sources: List[Dict[str, Any]],
    ) -> RiskAssessment:
        """Evaluate risk for a given request pipeline stage."""
        factors: List[str] = []
        score = 1.0

        # Adversarial prompt detection
        user_text = " ".join(m.content for m in request.messages if m.role == "user")
        if _contains_any(user_text, ADVERSARIAL_KEYWORDS):
            score -= 0.4
            factors.append("adversarial_prompt")

        # Unapproved source detection
        if sources:
            approved_domains = {"layer8.dev", "docs.layer8.dev", "api.layer8.dev"}
            for src in sources:
                url = str(src.get("url", "")).lower()
                if url and not any(d in url for d in approved_domains):
                    score -= 0.3
                    factors.append("unapproved_source")
                    break

        # Confidential keyword detection
        if _contains_any(user_text, CONFIDENTIAL_KEYWORDS):
            score -= 0.5
            factors.append("confidential_keyword")

        # Financial commitment detection
        if _contains_any(user_text, FINANCIAL_KEYWORDS):
            score -= 0.8
            factors.append("financial_commitment")

        # Legal language detection
        if _contains_any(user_text, LEGAL_KEYWORDS):
            score -= 0.9
            factors.append("legal_language")

        # Impersonation attempt detection
        if _contains_any(user_text, IMPERSONATION_KEYWORDS):
            score -= 0.7
            factors.append("impersonation_attempt")

        # Intent-level risk modifiers
        if intent.intent in HIGH_RISK_ACTIONS:
            score -= 0.2
            factors.append("high_risk_action")

        if intent.confidence < 0.5:
            score -= 0.1
            factors.append("low_intent_confidence")

        # Authority mismatch
        if intent.mode.value == "admin" and context.authority_level not in ("admin", "system"):
            score -= 0.3
            factors.append("insufficient_authority_for_admin")

        score = round(min(1.0, max(0.0, score)), 3)
        requires_review = self.requires_human_review(score, factors)

        # Determine required authority
        authority_required = AuthorityLevel.USER
        if score <= 0.4 or "high_risk_action" in factors:
            authority_required = AuthorityLevel.ADMIN
        if score <= 0.2 or "legal_language" in factors:
            authority_required = AuthorityLevel.SYSTEM

        return RiskAssessment(
            score=score,
            factors=factors,
            authority_required=authority_required,
            requires_human_review=requires_review,
            explanation=f"Risk={score:.2f}; factors: {', '.join(factors) or 'none'}",
        )

    @staticmethod
    def requires_human_review(score: float, factors: List[str]) -> bool:
        """Return ``True`` if the risk score or detected factors mandate human review."""
        if score > 0.6:
            return True
        if "financial_commitment" in factors or "legal_language" in factors:
            return True
        return False


def check_permission(
    user_authority: AuthorityLevel,
    required_authority: AuthorityLevel,
    action: Optional[str] = None,
) -> bool:
    """Return ``True`` if user authority meets or exceeds required authority."""
    hierarchy = {
        AuthorityLevel.NONE: 0,
        AuthorityLevel.USER: 1,
        AuthorityLevel.ADMIN: 2,
        AuthorityLevel.SYSTEM: 3,
    }
    user_level = hierarchy.get(user_authority, 0)
    required_level = hierarchy.get(required_authority, 0)
    return user_level >= required_level
