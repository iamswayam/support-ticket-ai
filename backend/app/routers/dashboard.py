from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Ticket, TicketPriority, TicketStatus
from ..schemas import DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])
db_dependency = Depends(get_db)


@router.get("/stats", response_model=DashboardStats)
def dashboard_stats(db: Session = db_dependency) -> DashboardStats:
    statement = select(
        func.count(Ticket.id),
        func.count(case((Ticket.status == TicketStatus.OPEN, 1))),
        func.count(case((Ticket.status == TicketStatus.RESOLVED, 1))),
        func.count(case((Ticket.priority == TicketPriority.CRITICAL, 1))),
    )
    total, open_count, resolved_count, critical_count = db.execute(statement).one()
    return DashboardStats(
        total=total,
        open=open_count,
        resolved=resolved_count,
        critical=critical_count,
    )
