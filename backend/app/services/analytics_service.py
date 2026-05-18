from datetime import datetime, timedelta, timezone

from sqlalchemy import case, extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket, TicketStatus
from app.schemas.analytics import (
    AnalyticsSummary,
    CategoryCount,
    DailyTicketCount,
    PriorityCount,
    SentimentCount,
    StatusCount,
)


class AnalyticsService:
    async def get_summary(self, db: AsyncSession, days: int = 30) -> AnalyticsSummary:
        since = datetime.now(timezone.utc) - timedelta(days=days)

        total = await db.scalar(select(func.count(Ticket.id)))
        open_count = await db.scalar(
            select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.open)
        )
        resolved_count = await db.scalar(
            select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.resolved)
        )
        ai_count = await db.scalar(
            select(func.count(Ticket.id)).where(Ticket.ai_processed.is_(True))
        )

        # Average resolution hours
        avg_hours_result = await db.scalar(
            select(
                func.avg(
                    extract("epoch", Ticket.resolved_at - Ticket.created_at) / 3600
                )
            ).where(Ticket.resolved_at.isnot(None))
        )

        # By category
        cat_rows = await db.execute(
            select(Ticket.category, func.count(Ticket.id).label("cnt"))
            .where(Ticket.category.isnot(None))
            .group_by(Ticket.category)
        )
        by_category = [CategoryCount(category=r.category, count=r.cnt) for r in cat_rows]

        # By priority
        pri_rows = await db.execute(
            select(Ticket.priority, func.count(Ticket.id).label("cnt"))
            .where(Ticket.priority.isnot(None))
            .group_by(Ticket.priority)
        )
        by_priority = [PriorityCount(priority=r.priority, count=r.cnt) for r in pri_rows]

        # By status
        stat_rows = await db.execute(
            select(Ticket.status, func.count(Ticket.id).label("cnt")).group_by(Ticket.status)
        )
        by_status = [StatusCount(status=r.status, count=r.cnt) for r in stat_rows]

        # By sentiment
        sent_rows = await db.execute(
            select(Ticket.sentiment, func.count(Ticket.id).label("cnt"))
            .where(Ticket.sentiment.isnot(None))
            .group_by(Ticket.sentiment)
        )
        by_sentiment = [SentimentCount(sentiment=r.sentiment, count=r.cnt) for r in sent_rows]

        # Daily trend (last N days)
        daily_rows = await db.execute(
            select(
                func.date_trunc("day", Ticket.created_at).label("day"),
                func.count(Ticket.id).label("cnt"),
            )
            .where(Ticket.created_at >= since)
            .group_by(func.date_trunc("day", Ticket.created_at))
            .order_by(func.date_trunc("day", Ticket.created_at))
        )
        daily_trend = [
            DailyTicketCount(date=str(r.day.date()), count=r.cnt) for r in daily_rows
        ]

        return AnalyticsSummary(
            total_tickets=total or 0,
            open_tickets=open_count or 0,
            resolved_tickets=resolved_count or 0,
            avg_resolution_hours=round(float(avg_hours_result), 2) if avg_hours_result else None,
            ai_processed_count=ai_count or 0,
            by_category=by_category,
            by_priority=by_priority,
            by_status=by_status,
            by_sentiment=by_sentiment,
            daily_trend=daily_trend,
        )


analytics_service = AnalyticsService()
