from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from ..analysis import AnalysisResponse, analyze_ticket
from ..crud import (
    create_ticket,
    get_ticket,
    list_tickets,
    update_ticket_analysis,
    update_ticket_status,
)
from ..database import get_db
from ..models import TicketPriority, TicketStatus
from ..schemas import (
    TicketAnalysisUpdate,
    TicketCreate,
    TicketResponse,
    TicketStatusUpdate,
)

router = APIRouter(prefix="/api/tickets", tags=["tickets"])
db_dependency = Depends(get_db)


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def create(data: TicketCreate, db: Session = db_dependency) -> TicketResponse:
    return TicketResponse.model_validate(create_ticket(db, data))


@router.get("", response_model=list[TicketResponse])
def list_all(
    search: str | None = Query(default=None, max_length=100),
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
    db: Session = db_dependency,
) -> list[TicketResponse]:
    tickets = list_tickets(db, search=search, status=status, priority=priority)
    return [TicketResponse.model_validate(ticket) for ticket in tickets]


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_one(ticket_id: int, db: Session = db_dependency) -> TicketResponse:
    ticket = get_ticket(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return TicketResponse.model_validate(ticket)


@router.post("/{ticket_id}/analyze", response_model=AnalysisResponse)
async def analyze(ticket_id: int, db: Session = db_dependency) -> AnalysisResponse:
    ticket = await run_in_threadpool(get_ticket, db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return await analyze_ticket(ticket)


@router.patch("/{ticket_id}/status", response_model=TicketResponse)
def change_status(
    ticket_id: int,
    data: TicketStatusUpdate,
    db: Session = db_dependency,
) -> TicketResponse:
    ticket = get_ticket(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return TicketResponse.model_validate(update_ticket_status(db, ticket, data))


@router.patch("/{ticket_id}/analysis", response_model=TicketResponse)
def accept_analysis(
    ticket_id: int,
    data: TicketAnalysisUpdate,
    db: Session = db_dependency,
) -> TicketResponse:
    ticket = get_ticket(db, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return TicketResponse.model_validate(update_ticket_analysis(db, ticket, data))
