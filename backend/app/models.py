import enum
from datetime import UTC, datetime

from sqlalchemy import CheckConstraint, DateTime, Enum, Index, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TicketStatus(str, enum.Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"


class TicketPriority(str, enum.Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class TicketCategory(str, enum.Enum):
    TECHNICAL = "Technical"
    BILLING = "Billing"
    ACCOUNT = "Account"
    OTHER = "Other"


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Open', 'In Progress', 'Resolved')",
            name="ck_ticket_status",
        ),
        CheckConstraint(
            "priority IS NULL OR priority IN ('Low', 'Medium', 'High', 'Critical')",
            name="ck_ticket_priority",
        ),
        CheckConstraint(
            "category IS NULL OR category IN ('Technical', 'Billing', 'Account', 'Other')",
            name="ck_ticket_category",
        ),
        CheckConstraint("length(customer_name) BETWEEN 1 AND 120", name="ck_customer_name"),
        CheckConstraint("length(email) BETWEEN 1 AND 254", name="ck_ticket_email"),
        CheckConstraint("length(title) BETWEEN 1 AND 160", name="ck_ticket_title"),
        CheckConstraint("length(description) BETWEEN 1 AND 5000", name="ck_ticket_description"),
        CheckConstraint("summary IS NULL OR length(summary) BETWEEN 1 AND 500", name="ck_ticket_summary"),
        Index("ix_tickets_status", "status"),
        Index("ix_tickets_priority", "priority"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus, values_callable=lambda values: [value.value for value in values]),
        nullable=False,
        default=TicketStatus.OPEN,
    )
    priority: Mapped[TicketPriority | None] = mapped_column(
        Enum(TicketPriority, values_callable=lambda values: [value.value for value in values]),
        nullable=True,
    )
    category: Mapped[TicketCategory | None] = mapped_column(
        Enum(TicketCategory, values_callable=lambda values: [value.value for value in values]),
        nullable=True,
    )
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )
