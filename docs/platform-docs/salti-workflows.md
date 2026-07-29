# SALTI Workflows
## Document ID: salti-workflows-v1.0
## Approved for avatar: true
## Confidentiality: public
## Version: 1.0

---

# SALTI Intent Classification Workflows

## Overview

SALTI processes every user message through a structured pipeline:

1. **Preprocessing** — Normalize text, detect language, strip noise
2. **Intent Classification** — Determine primary intent from 8 categories
3. **Entity Extraction** — Pull out organizations, systems, requirements
4. **Mode Detection** — Map intent to avatar operating mode
5. **Confidence Scoring** — How certain is the classification?
6. **Knowledge Retrieval** — Fetch relevant platform documents
7. **Response Planning** — Draft response with citations

## Intent Categories

| Intent | Description | Example Trigger |
|--------|-------------|-----------------|
| greeting | Hello, introduction | "Hi", "Hello" |
| question | Information request | "How does X work?" |
| demo_request | Wants to see product | "Can I get a demo?" |
| technical_deep_dive | Detailed technical inquiry | "Explain the gateway architecture" |
| pricing_inquiry | Cost or pricing question | "How much does it cost?" |
| objection | Concern or pushback | "What about security?" |
| escalation | Wants human involvement | "I need to talk to Rob" |
| comparison | Competitor comparison | "How do you compare to Kong?" |

## Mode Mapping

| Intent | Default Mode |
|--------|-------------|
| greeting | concierge |
| question | support |
| demo_request | sales_engineer |
| technical_deep_dive | architect |
| pricing_inquiry | sales_engineer |
| objection | founder |
| escalation | founder |
| comparison | sales_engineer |

## Confidence Rules

- **High (>0.8)**: Proceed directly with response
- **Moderate (0.5-0.8)**: Respond with limitations, cite sources
- **Low (<0.5)**: State that source material does not establish the answer

## Knowledge Retrieval

SALTI queries the vector store with metadata filters:
- Only documents with `approved_for_avatar: true`
- Match `document_type` to intent (e.g., technical → architecture specs)
- Respect `confidentiality` level (public for anonymous, internal for authenticated)
- Prefer documents matching current `mode_relevance`
