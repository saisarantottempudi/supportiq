import enum
import json
from typing import TypedDict

import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.logging import logger
from app.models.ticket import TicketCategory, TicketPriority, TicketSentiment

CLASSIFICATION_PROMPT = """You are a customer support triage AI at a large e-commerce company.

Analyze the following support ticket and return a JSON object with these fields:
- category: one of [billing, technical, account, shipping, returns, general]
- priority: one of [low, medium, high, critical]
  - critical: system outage, payment fraud, account breach
  - high: payment failures, complete feature broken, urgent deadline
  - medium: partial feature issues, billing questions, account access
  - low: general questions, minor UI issues, feature requests
- sentiment: one of [positive, neutral, negative, frustrated]
- summary: 1-2 sentence summary of the issue
- confidence: float 0.0-1.0 indicating classification confidence

Ticket Subject: {subject}
Ticket Body: {body}

Respond ONLY with valid JSON. No explanation, no markdown, just JSON."""

RESPONSE_DRAFT_PROMPT = """You are a helpful, empathetic customer support agent at a large e-commerce company.

Draft a professional, warm response to this customer support ticket. The response should:
- Acknowledge their issue with empathy
- Provide clear, actionable next steps
- Be concise (150-250 words)
- Not make promises you can't keep
- End with a reassuring close

Ticket Details:
- Subject: {subject}
- Category: {category}
- Priority: {priority}
- Customer Message: {body}

Write only the response body. No subject line, no JSON."""


class ClassificationResult(TypedDict):
    category: str
    priority: str
    sentiment: str
    summary: str
    confidence: float


class AIClassifier:
    def __init__(self) -> None:
        self._client: anthropic.Anthropic | None = None

    @property
    def client(self) -> anthropic.Anthropic:
        if self._client is None:
            self._client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        return self._client

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def classify(self, subject: str, body: str) -> ClassificationResult:
        log = logger.bind(subject=subject[:50])
        log.info("classifying_ticket")

        message = self.client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=512,
            messages=[
                {
                    "role": "user",
                    "content": CLASSIFICATION_PROMPT.format(subject=subject, body=body),
                }
            ],
        )

        raw = message.content[0].text.strip()
        result: ClassificationResult = json.loads(raw)

        # Normalize and validate
        result["category"] = _coerce(result.get("category", "general"), TicketCategory, "general")
        result["priority"] = _coerce(result.get("priority", "medium"), TicketPriority, "medium")
        result["sentiment"] = _coerce(result.get("sentiment", "neutral"), TicketSentiment, "neutral")
        result["confidence"] = float(result.get("confidence", 0.8))

        log.info("ticket_classified", category=result["category"], priority=result["priority"])
        return result

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def draft_response(
        self,
        subject: str,
        body: str,
        category: str,
        priority: str,
    ) -> str:
        log = logger.bind(subject=subject[:50])
        log.info("drafting_response")

        message = self.client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": RESPONSE_DRAFT_PROMPT.format(
                        subject=subject,
                        body=body,
                        category=category,
                        priority=priority,
                    ),
                }
            ],
        )

        draft = message.content[0].text.strip()
        log.info("draft_response_generated", length=len(draft))
        return draft


def _coerce(value: str, enum_cls: type[enum.Enum], default: str) -> str:
    valid = {e.value for e in enum_cls}
    return value if value in valid else default


ai_classifier = AIClassifier()
