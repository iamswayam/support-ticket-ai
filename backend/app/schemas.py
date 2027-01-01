from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from .models import TicketCategory, TicketPriority, TicketStatus


class TicketCreate(BaseModel):
    customer_name: str = Field(min_length=1, max_length=120)
    email: EmailStr = Field(max_length=254)
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, max_length=5000)

    @field_validator("customer_name", "title", "description")
    @classmethod
    def require_non_whitespace(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value.strip()


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketAnalysisUpdate(BaseModel):
    summary: str = Field(min_length=1, max_length=500)
    category: TicketCategory
    priority: TicketPriority

    @field_validator("summary")
    @classmethod
    def require_non_blank_summary(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: str
    email: str
    title: str
    description: str
    status: TicketStatus
    priority: TicketPriority | None = None
    category: TicketCategory | None = None
    summary: str | None = None
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def normalize_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


class DashboardStats(BaseModel):
    total: int
    open: int
    resolved: int
    critical: int
