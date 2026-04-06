from datetime import date
from typing import Optional, List
from fastapi import FastAPI, Depends, HTTPException, Header
from sqlmodel import Field, SQLModel, create_engine, Session, select, func, desc

class Record(SQLModel, table = True):
	id: Optional[int] = Field(default = None, primary_key = True)
	amount: float
	type: str
	category: str
	transaction_date: date
	description: Optional[str] = None
	uid: int = Field(foreign_key = "user.id")

class User(SQLModel, table = True):
	id: Optional[int] = Field(default = None, primary_key = True)
	username: str = Field(unique = True, index = True)
	role: str = Field(default = "viewer")
	active: bool = Field(default = True)

db_file = "finance_records.db"
sqlite_url = f"sqlite:///{db_file}"
engine = create_engine(sqlite_url, connect_args = {"check_same_thread": False})

def create_db():
	SQLModel.metadata.create_all(engine)

app = FastAPI(title = "Fintech Dashboard")

@app.on_event("startup")
def on_startup():
	create_db()

@app.get("/")
def get_health():
	return {"status": "Backend Working"}

def get_session():
	with Session(engine) as session:
		yield session
	
@app.post("/users")
def create_user(user: User, session: Session = Depends(get_session)):
	state = select(User).where(User.username == user.username)
	exists = session.exec(state).first()
	if exists:
		raise HTTPException(status_code = 400, detail = "Username already exists")
	session.add(user)
	session.commit()
	session.refresh(user)
	return user

def get_current_user(user_id: int = Header(..., description="Input the user id"), session: Session = Depends(get_session)):
	user = session.get(User, user_id)
	if not user:
		raise HTTPException(status_code = 401, detail = "User not found")
	if not user.active:
		raise HTTPException(status_code = 403, detail = "User account is inactive")
	return user

def requires_role(allowed: List[str]):
	def role_check(user: User = Depends(get_current_user)):
		role = user.role.lower()
		if role not in allowed:
			raise HTTPException(status_code = 403, detail = f"Requires one of the following roles: {allowed}")
		return user
	return role_check

@app.post("/records/", response_model = Record)
def create_record(record: Record, session: Session = Depends(get_session), user: User = Depends(requires_role(["admin"]))):
	assert user.id is not None, "Include a valid ID"
	if isinstance(record.transaction_date, str):
		record.transaction_date = date.fromisoformat(record.transaction_date)
	if record.uid is None or record.uid == 0:
		record.uid = user.id
	session.add(record)
	session.commit()
	session.refresh(record)
	return record

@app.get("/records/", response_model = List[Record])
def get_records(session: Session = Depends(get_session), user: User = Depends(requires_role(["viewer", "analyst"]))):
	records = session.exec(select(Record)).all()
	return records


@app.put("/records/{record_id}", response_model=Record)
def update_record(record_id: int, updated_data: Record, session: Session = Depends(get_session), user: User = Depends(requires_role(["admin"]))):
    record = session.get(Record, record_id)
    if not record:
        raise HTTPException(status_code = 404, detail = "Record not found")
    record.amount = updated_data.amount
    record.type = updated_data.type
    record.category = updated_data.category
    if isinstance(updated_data.transaction_date, str):
        record.transaction_date = date.fromisoformat(updated_data.transaction_date)
    else:
        record.transaction_date = updated_data.transaction_date
    record.description = updated_data.description
    session.add(record)
    session.commit()
    session.refresh(record)
    return record

@app.delete("/records/{record_id}")
def delete_record(record_id: int, session: Session = Depends(get_session), user: User = Depends(requires_role(["admin"]))):
    record = session.get(Record, record_id)
    if not record:
        raise HTTPException(status_code = 404, detail = "Record not found")
    session.delete(record)
    session.commit()
    return {"message": "Record deleted successfully"}

@app.get("/dashboard/summary")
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

@app.get("/dashboard/category-totals")
def get_category_totals(session: Session = Depends(get_session), user: User = Depends(requires_role(["admin", "analyst"]))):  
    stmt = select(Record.category, func.sum(Record.amount)).group_by(Record.category)
    results = session.exec(stmt).all()
    return [{"category": row[0], "total": row[1]} for row in results]

@app.get("/dashboard/recent")
def get_recent_activity(session: Session = Depends(get_session), user: User = Depends(requires_role(["admin", "analyst"]))):
    stmt = select(Record).order_by(desc(Record.transaction_date)).limit(5)
    return session.exec(stmt).all()