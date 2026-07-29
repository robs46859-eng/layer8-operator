# Frequently Asked Questions
## Document ID: faq-v1.0
## Approved for avatar: true
## Confidentiality: public
## Version: 1.0

---

## What is Layer8?

Layer8 is an AI API gateway that adds governance, reasoning, and resilience to any AI-powered application. It sits between your users and your AI models, ensuring every interaction is intentional, safe, and auditable.

## What does SALTI do?

SALTI (Situation Awareness & Language-based Task Intelligence) is the reasoning layer. It understands what the user wants, retrieves relevant context, plans the best response, and learns from outcomes.

## What does Arkham do?

Arkham is the adversarial review layer. It tests every response for safety, policy compliance, and manipulation. It can detect when someone is trying to jailbreak the system or extract confidential information.

## What does BEAVE do?

BEAVE (Behavioral Evaluation & Adaptive Validation Engine) maintains memory, repairs broken workflows, and improves system resilience over time. It ensures the system gets better with every interaction.

## How is this different from a regular chatbot?

A chatbot answers questions. The Layer8 Operator demonstrates a full governance architecture. It discloses itself, operates within authority levels, shows its reasoning process, maintains audit trails, and escalates when appropriate. It is a live product demo, not a scripted conversation.

## Can the avatar make commitments on Rob's behalf?

No. The avatar operates at authority levels 0-2 for the initial release:
- Level 0: Presenter (explains and answers)
- Level 1: Concierge (qualifies and gathers info)
- Level 2: Assistant (drafts materials for Rob's approval)

Scheduling meetings (Level 3) is enabled in limited form. Binding commitments require human review.

## How does the avatar know what it can and cannot say?

It has three separate knowledge stores:
1. Identity profile — stable representation of Rob, never changed by conversation
2. Platform knowledge — approved documentation with metadata and version control
3. Operational memory — per-session information learned from the current conversation

The avatar never treats new information as authoritative without verification.

## What modes does the avatar support?

Six operating modes: Founder (vision/mission), Architect (technical design), Sales Engineer (discovery), Demonstration (self-explanation), Support (troubleshooting), and Red-team (adversarial demo).

## Is my data secure?

Yes. All interactions are authenticated, encrypted in transit, and audited. The avatar does not retain personal data beyond the operational memory for the current session unless explicitly authorized. Arkham reviews every response for data leakage.
