import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.ticket import TicketCategory, TicketPriority, TicketSentiment, TicketStatus


class TicketCreate(BaseModel):
    subject: str = Field(..., min_length=3, max_length=255)
    body: str = Field(..., min_length=10)
    customer_email: EmailStr
    customer_name: str | None = Field(None, max_length=255)


class TicketUpdate(BaseModel):
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    category: TicketCategory | None = None
    assigned_to_id: uuid.UUID | None = None
    resolution_notes: str | None = None


class TicketResponse(BaseModel):
    id: uuid.UUID
    subject: str
    body: str
    customer_email: str
    customer_name: str | None
    status: TicketStatus
    priority: TicketPriority | None
    category: TicketCategory | None
    sentiment: TicketSentiment | None
    ai_summary: str | None
    ai_draft_response: str | None
    ai_confidence: float | None
    ai_processed: bool
    resolution_notes: str | None
    resolved_at: datetime | None
    assigned_to_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TicketListResponse(BaseModel):
    items: list[TicketResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class CommentCreate(BaseModel):
    body: str = Field(..., min_length=1)
    is_internal: bool = True


class CommentResponse(BaseModel):
    id: uuid.UUID
    ticket_id: uuid.UUID
    author_id: uuid.UUID | None
    body: str
    is_internal: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TicketResolveRequest(BaseModel):
    resolution_notes: str | None = None
