from fastapi import APIRouter, Depends
from sqlmodel import Session, select, func, desc
from app.database import get_session
from app.models.user import User
from app.models.record import Record
from app.security import requires_role

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary")
def get_dashboard_summary(session: Session = Depends(get_session), user: User = Depends(requires_role(["admin", "analyst"]))):
    income_stmt = select(func.coalesce(func.sum(Record.amount), 0)).where(Record.type == "income")
    total_income = session.exec(income_stmt).one()
    expense_stmt = select(func.coalesce(func.sum(Record.amount), 0)).where(Record.type == "expense")
    total_expense = session.exec(expense_stmt).one()
    net_balance = total_income - total_expense
    return {
        "total_income": total_income,
        "total_expenses": total_expense,
        "net_balance": net_balance
    }

@router.get("/category-totals")
def get_category_totals(session: Session = Depends(get_session), user: User = Depends(requires_role(["admin", "analyst"]))):
    stmt = select(Record.category, func.sum(Record.amount)).group_by(Record.category)
    results = session.exec(stmt).all()
    return [{"category": row[0], "total": row[1]} for row in results]

@router.get("/recent")
def get_recent_activity(session: Session = Depends(get_session), user: User = Depends(requires_role(["admin", "analyst"]))):
    stmt = select(Record).order_by(desc(Record.transaction_date)).limit(5)
    return session.exec(stmt).all()
