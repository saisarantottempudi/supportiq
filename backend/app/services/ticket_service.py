import uuid
from datetime import datetime, timezone
from math import ceil

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.logging import logger
from app.models.ticket import Ticket, TicketComment, TicketStatus
from app.schemas.ticket import CommentCreate, TicketCreate, TicketUpdate


class TicketService:
    async def create(self, db: AsyncSession, data: TicketCreate) -> Ticket:
        ticket = Ticket(**data.model_dump())
        db.add(ticket)
        await db.flush()
        await db.refresh(ticket)
        logger.info("ticket_created", ticket_id=str(ticket.id), email=ticket.customer_email)
        return ticket

    async def get(self, db: AsyncSession, ticket_id: uuid.UUID) -> Ticket | None:
        result = await db.execute(
            select(Ticket)
            .where(Ticket.id == ticket_id)
            .options(selectinload(Ticket.comments))
        )
        return result.scalar_one_or_none()

    async def list(
        self,
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        status: TicketStatus | None = None,
        category: str | None = None,
        priority: str | None = None,
        search: str | None = None,
    ) -> tuple[list[Ticket], int]:
        query = select(Ticket)

        if status:
            query = query.where(Ticket.status == status)
        if category:
            query = query.where(Ticket.category == category)
        if priority:
            query = query.where(Ticket.priority == priority)
        if search:
            like = f"%{search}%"
            query = query.where(
                Ticket.subject.ilike(like) | Ticket.body.ilike(like) | Ticket.customer_email.ilike(like)
            )

        count_result = await db.execute(select(func.count()).select_from(query.subquery()))
        total = count_result.scalar_one()

        query = query.order_by(Ticket.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        return result.scalars().all(), total

    async def update(self, db: AsyncSession, ticket: Ticket, data: TicketUpdate) -> Ticket:
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(ticket, field, value)
        await db.flush()
        await db.refresh(ticket)
        return ticket

    async def resolve(self, db: AsyncSession, ticket: Ticket, notes: str | None = None) -> Ticket:
        ticket.resolve(notes)
        await db.flush()
        await db.refresh(ticket)
        logger.info("ticket_resolved", ticket_id=str(ticket.id))
        return ticket

    async def add_comment(
        self, db: AsyncSession, ticket: Ticket, data: CommentCreate, author_id: uuid.UUID | None = None
    ) -> TicketComment:
        comment = TicketComment(
            ticket_id=ticket.id,
            author_id=author_id,
            body=data.body,
            is_internal=data.is_internal,
        )
        db.add(comment)
        await db.flush()
        await db.refresh(comment)
        return comment


ticket_service = TicketService()
