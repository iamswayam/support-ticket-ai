from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from .models import Ticket, TicketPriority, TicketStatus
from .schemas import TicketAnalysisUpdate, TicketCreate, TicketStatusUpdate


def create_ticket(db: Session, data: TicketCreate) -> Ticket:
    ticket = Ticket(
        customer_name=data.customer_name,
        email=str(data.email),
        title=data.title,
        description=data.description,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def get_ticket(db: Session, ticket_id: int) -> Ticket | None:
    return db.scalar(select(Ticket).where(Ticket.id == ticket_id))


def list_tickets(
    db: Session,
    search: str | None = None,
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
) -> list[Ticket]:
    statement = select(Ticket)

    search = search.strip() if search else ""
    if search:
        escaped_search = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        term = f"%{escaped_search}%"
        statement = statement.where(
            or_(
                Ticket.title.ilike(term, escape="\\"),
                Ticket.customer_name.ilike(term, escape="\\"),
            )
        )
    if status:
        statement = statement.where(Ticket.status == status)
    if priority:
        statement = statement.where(Ticket.priority == priority)

    statement = statement.order_by(Ticket.created_at.desc(), Ticket.id.desc())
    return list(db.scalars(statement).all())


def update_ticket_status(db: Session, ticket: Ticket, data: TicketStatusUpdate) -> Ticket:
    ticket.status = data.status
    db.commit()
    db.refresh(ticket)
    return ticket


def update_ticket_analysis(db: Session, ticket: Ticket, data: TicketAnalysisUpdate) -> Ticket:
    ticket.summary = data.summary
    ticket.category = data.category
    ticket.priority = data.priority
    db.commit()
    db.refresh(ticket)
    return ticket
