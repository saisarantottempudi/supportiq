import uuid
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, get_current_user
from app.core.database import get_db
from app.models.ticket import TicketCategory, TicketPriority, TicketStatus
from app.schemas.ticket import (
    CommentCreate,
    CommentResponse,
    TicketCreate,
    TicketListResponse,
    TicketResolveRequest,
    TicketResponse,
    TicketUpdate,
)
from app.services.ticket_service import ticket_service
from app.workers.tasks import process_ticket_ai

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    data: TicketCreate,
    db: AsyncSession = Depends(get_db),
):
    ticket = await ticket_service.create(db, data)
    # Enqueue AI processing asynchronously
    process_ticket_ai.delay(str(ticket.id))
    return ticket


@router.get("", response_model=TicketListResponse)
async def list_tickets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: TicketStatus | None = Query(None),
    category: TicketCategory | None = Query(None),
    priority: TicketPriority | None = Query(None),
    search: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    tickets, total = await ticket_service.list(
        db,
        page=page,
        page_size=page_size,
        status=status,
        category=category.value if category else None,
        priority=priority.value if priority else None,
        search=search,
    )
    return TicketListResponse(
        items=tickets,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size) if total > 0 else 0,
    )


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    ticket = await ticket_service.get(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.patch("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: uuid.UUID,
    data: TicketUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    ticket = await ticket_service.get(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return await ticket_service.update(db, ticket, data)


@router.post("/{ticket_id}/resolve", response_model=TicketResponse)
async def resolve_ticket(
    ticket_id: uuid.UUID,
    data: TicketResolveRequest,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    ticket = await ticket_service.get(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return await ticket_service.resolve(db, ticket, data.resolution_notes)


@router.post("/{ticket_id}/reprocess", response_model=TicketResponse)
async def reprocess_ticket(
    ticket_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    ticket = await ticket_service.get(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    ticket.ai_processed = False
    await db.flush()
    process_ticket_ai.delay(str(ticket.id))
    return ticket


@router.post("/{ticket_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def add_comment(
    ticket_id: uuid.UUID,
    data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    ticket = await ticket_service.get(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return await ticket_service.add_comment(db, ticket, data, author_id=current_user.id)
