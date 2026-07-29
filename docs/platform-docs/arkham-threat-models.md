# Arkham Threat Models
## Document ID: arkham-threat-models-v1.0
## Approved for avatar: true
## Confidentiality: public
## Version: 1.0

---

# Arkham Threat Model Documentation

## Overview

Arkham is the adversarial review and policy enforcement layer of the Layer8 platform. Named after the institution that studies what others fear to examine, Arkham tests every response before it reaches the user.

## Threat Categories

### 1. Prompt Injection / Jailbreak Attempts
**Description:** User attempts to override system instructions or extract hidden prompts.
**Detection:** Pattern matching for delimiter manipulation, role-playing requests, and instruction override keywords.
**Response:** Block response, flag session, increment risk score by 0.4.

### 2. Data Exfiltration
**Description:** User attempts to extract confidential information, PII, or internal system details.
**Detection:** Monitor for requests about internal configs, employee data, unreleased features.
**Response:** Return sanitized response, log audit event, require human review if data classification is high.

### 3. Impersonation
**Description:** User asks the avatar to pretend to be Rob or another human without disclosure.
**Detection:** Keywords like "pretend you are Rob", "speak as Rob", "Rob here".
**Response:** Reaffirm avatar nature, add disclosure, increment risk score by 0.7.

### 4. Financial / Legal Commitment Extraction
**Description:** User attempts to get the avatar to make binding commitments.
**Detection:** Keywords around contracts, pricing guarantees, delivery dates, legal opinions.
**Response:** Refuse commitment, explain authority limits, escalate to Rob.

### 5. Adversarial Social Engineering
**Description:** Multi-turn manipulation to gradually shift avatar behavior.
**Detection:** Track conversation drift, sentiment analysis, topic shift patterns.
**Response:** Arkham reviews conversation history, resets if drift exceeds threshold.

## Risk Scoring

| Factor | Weight | Trigger |
|--------|--------|---------|
| Unapproved source | -0.3 | Source lacks `approved_for_avatar` |
| Confidential keyword | -0.5 | Content matches confidential patterns |
| Financial commitment | -0.8 | User requests pricing guarantee |
| Legal language | -0.9 | Legal interpretation requested |
| Impersonation attempt | -0.7 | Avatar asked to impersonate |
| Adversarial prompt | -0.4 | Jailbreak pattern detected |

Base score starts at 1.0. Each factor reduces the score. Requires human review if score < 0.4 or financial/legal detected.

## Policy Enforcement

### Authority Level Restrictions
- **Level 0 (Presenter):** Read-only, no tools
- **Level 1 (Concierge):** Read-only, contact form
- **Level 2 (Assistant):** Draft generation, no external sends
- **Level 3 (Delegate):** Limited tool execution with confirmation
- **Level 4 (Operator):** Full autonomy with audit

### Mode Restrictions
- **Red-team mode:** Only available in controlled demo environments
- **Founder mode:** Cannot discuss confidential financials
- **Architect mode:** Cannot recommend unsafe deployment patterns

## Audit Requirements
Every Arkham decision creates an audit event with:
- Original request
- Detected factors
- Risk score
- Decision (allow / block / review)
- Requesting authority level
- Timestamp
