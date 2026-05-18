from pydantic import BaseModel


class CategoryCount(BaseModel):
    category: str
    count: int


class PriorityCount(BaseModel):
    priority: str
    count: int


class StatusCount(BaseModel):
    status: str
    count: int


class DailyTicketCount(BaseModel):
    date: str
    count: int


class SentimentCount(BaseModel):
    sentiment: str
    count: int


class AnalyticsSummary(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    avg_resolution_hours: float | None
    ai_processed_count: int
    by_category: list[CategoryCount]
    by_priority: list[PriorityCount]
    by_status: list[StatusCount]
    by_sentiment: list[SentimentCount]
    daily_trend: list[DailyTicketCount]
