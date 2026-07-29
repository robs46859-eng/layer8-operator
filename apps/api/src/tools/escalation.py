"""
Escalation pipeline for Layer8 Operator.

When Arkham detects high-risk scenarios or the avatar encounters
contractual/legal/financial questions, this module creates a compact
briefing and sends it to Rob.
"""
import os
from typing import Optional
from datetime import datetime

from src.models.schemas import AuditEvent


class EscalationManager:
    """Manages human escalation workflow for the Layer8 Operator."""

    def __init__(self, contact_email: Optional[str] = None):
        self.contact_email = contact_email or os.getenv("ESCALATION_EMAIL", "rob@salti8.com")

    def create_briefing(
        self,
        customer_name: str,
        organization: str,
        request: str,
        need: str,
        risk: str,
        avatar_action: str,
        recommended_next_step: str,
    ) -> str:
        """
        Create a compact escalation briefing.

        Returns:
            Formatted briefing string suitable for email or notification
        """
        briefing = f"""
╔══════════════════════════════════════════════════════════╗
║  LAYER8 OPERATOR — ESCALATION BRIEFING                   ║
║  {datetime.now().isoformat()}                              ║
╠══════════════════════════════════════════════════════════╣
  Customer:     {customer_name}
  Organization: {organization}
  ────────────────────────────────────────────────────────
  Request:      {request}
  Need:         {need}
  Risk:         {risk}
  ────────────────────────────────────────────────────────
  Avatar action:
    {avatar_action}
  ────────────────────────────────────────────────────────
  Recommended next step:
    {recommended_next_step}
╚══════════════════════════════════════════════════════════╝
""".strip()

        return briefing

    def from_audit_event(self, event: AuditEvent, context: dict) -> str:
        """Generate briefing from an audit event."""
        return self.create_briefing(
            customer_name=context.get("lead_name", "Unknown"),
            organization=context.get("organization", "Unknown"),
            request=context.get("last_user_message", "Unknown request"),
            need=context.get("customer_problem", "Unknown"),
            risk=f"Risk score {event.risk_score}: {event.decision}",
            avatar_action="Reviewed by Arkham policy engine. No autonomous action taken.",
            recommended_next_step="Founder review and discovery call recommended.",
        )

    async def send_escalation(self, briefing: str) -> bool:
        """
        Send escalation briefing to configured contact.

        In production, this would integrate with:
        - Email service (SendGrid, AWS SES)
        - Slack/Teams webhook
        - PagerDuty for critical issues
        """
        print(f"\n[ESCALATION] Sending to {self.contact_email}\n")
        print(briefing)
        print("\n[ESCALATION] End of briefing\n")
        # TODO: Integrate with actual email service
        return True


# Singleton
_escalation_manager = None


def get_escalation_manager() -> EscalationManager:
    global _escalation_manager
    if _escalation_manager is None:
        _escalation_manager = EscalationManager()
    return _escalation_manager
