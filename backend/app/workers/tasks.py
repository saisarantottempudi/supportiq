import asyncio
import uuid

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.core.logging import logger
from app.models.ticket import Ticket
from app.services.classifier import ai_classifier
from app.workers.celery_app import celery_app


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    name="tasks.process_ticket_ai",
)
def process_ticket_ai(self, ticket_id: str) -> dict:
    """Classify a ticket and generate a draft response using Claude."""
    try:
        return asyncio.run(_process_ticket_ai_async(ticket_id))
    except Exception as exc:
        logger.error("task_failed", ticket_id=ticket_id, error=str(exc))
        raise self.retry(exc=exc)


async def _process_ticket_ai_async(ticket_id: str) -> dict:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Ticket).where(Ticket.id == uuid.UUID(ticket_id)))
        ticket = result.scalar_one_or_none()

        if not ticket:
            logger.warning("ticket_not_found_for_ai", ticket_id=ticket_id)
            return {"status": "not_found"}

        if ticket.ai_processed:
            return {"status": "already_processed"}

        log = logger.bind(ticket_id=ticket_id)
        log.info("ai_processing_started")

        # Classify
        classification = ai_classifier.classify(ticket.subject, ticket.body)
        ticket.category = classification["category"]
        ticket.priority = classification["priority"]
        ticket.sentiment = classification["sentiment"]
        ticket.ai_summary = classification["summary"]
        ticket.ai_confidence = classification["confidence"]

        # Draft response
        draft = ai_classifier.draft_response(
            subject=ticket.subject,
            body=ticket.body,
            category=classification["category"],
            priority=classification["priority"],
        )
        ticket.ai_draft_response = draft
        ticket.ai_processed = True

        await db.commit()
        log.info("ai_processing_complete", category=ticket.category, priority=str(ticket.priority))

        return {
            "status": "success",
            "ticket_id": ticket_id,
            "category": ticket.category,
            "priority": str(ticket.priority),
        }
