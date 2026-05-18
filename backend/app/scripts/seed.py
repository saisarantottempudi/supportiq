"""Seed database with realistic sample data."""
import asyncio
import random
from datetime import datetime, timedelta, timezone

from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.ticket import (
    Ticket,
    TicketCategory,
    TicketPriority,
    TicketSentiment,
    TicketStatus,
)
from app.models.user import User, UserRole

SAMPLE_TICKETS = [
    ("Charged twice for my order #45231", "I was charged twice for order #45231 placed last Friday. Please refund the duplicate charge immediately.", "billing", "high", "frustrated"),
    ("Cannot login to my account", "I've been trying to login for 2 days. Reset password emails are not arriving. This is very frustrating!", "account", "high", "frustrated"),
    ("Order #56789 not delivered after 3 weeks", "My order was supposed to arrive 2 weeks ago. The tracking just says 'in transit'. Where is it?", "shipping", "high", "negative"),
    ("How do I return a defective item?", "I received a damaged product. The screen has a crack. How do I initiate a return?", "returns", "medium", "negative"),
    ("App crashes on iPhone 15 Pro", "The mobile app keeps crashing when I try to checkout. iOS 17.2. Please fix this urgent!", "technical", "critical", "frustrated"),
    ("Question about subscription plans", "Can you explain the difference between the Pro and Enterprise plans? I'm looking to upgrade.", "billing", "low", "neutral"),
    ("Great service, just a small question", "I love the product! Quick question - can I change my delivery address after placing an order?", "shipping", "low", "positive"),
    ("API rate limit documentation unclear", "The docs say 1000 req/hour but I'm getting 429 errors at 500 requests. Is this a bug?", "technical", "medium", "neutral"),
    ("Account hacked - unauthorized transactions", "Someone has accessed my account and made 3 unauthorized purchases. Please freeze my account NOW.", "account", "critical", "frustrated"),
    ("Wrong item received", "I ordered a blue XL shirt but received a red M. Order #78923.", "returns", "high", "negative"),
    ("Export feature not working", "The CSV export button does nothing when clicked. Chrome 120, Windows 11.", "technical", "medium", "neutral"),
    ("Discount code not applying", "I have a valid discount code SAVE20 but it says 'invalid'. The email says it expires next month.", "billing", "medium", "negative"),
    ("Can I get a VAT invoice?", "I need a VAT invoice for order #34521 for my company's accounting. Please send it to billing@company.com", "billing", "low", "neutral"),
    ("Tracking number not working", "The tracking number you sent doesn't work on DHL's website. It just says 'not found'.", "shipping", "medium", "negative"),
    ("Feature request: dark mode", "Would love a dark mode option in the dashboard. Many of us work late and it would help a lot.", "general", "low", "positive"),
]


async def seed():
    async with AsyncSessionLocal() as db:
        # Create admin user
        admin = User(
            email="admin@supportiq.dev",
            full_name="Admin User",
            hashed_password=hash_password("Admin@1234"),
            role=UserRole.admin,
        )
        agent = User(
            email="agent@supportiq.dev",
            full_name="Support Agent",
            hashed_password=hash_password("Agent@1234"),
            role=UserRole.agent,
        )
        db.add_all([admin, agent])
        await db.flush()

        # Create tickets spanning the last 30 days
        for i, (subject, body, category, priority, sentiment) in enumerate(SAMPLE_TICKETS):
            created_at = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 29))
            status = random.choice(["open", "open", "in_progress", "resolved"])
            resolved_at = None
            if status == "resolved":
                resolved_at = created_at + timedelta(hours=random.randint(1, 48))

            ticket = Ticket(
                subject=subject,
                body=body,
                customer_email=f"customer{i + 1}@example.com",
                customer_name=f"Customer {i + 1}",
                status=TicketStatus(status),
                priority=TicketPriority(priority),
                category=TicketCategory(category),
                sentiment=TicketSentiment(sentiment),
                ai_summary=f"Customer reports: {subject[:80]}",
                ai_draft_response=f"Thank you for reaching out. We understand your concern about '{subject[:50]}'. Our team is looking into this and will resolve it within 24 hours.",
                ai_confidence=round(random.uniform(0.75, 0.99), 2),
                ai_processed=True,
                created_at=created_at,
                updated_at=created_at,
                resolved_at=resolved_at,
            )
            db.add(ticket)

        await db.commit()
        print("✓ Seeded: 1 admin, 1 agent, 15 sample tickets")


if __name__ == "__main__":
    asyncio.run(seed())
