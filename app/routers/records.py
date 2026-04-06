from typing import List
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.database import get_session
from app.models.user import User
from app.models.record import Record
from app.security import requires_role

router = APIRouter(prefix="/records", tags=["Records"])

@router.post("/", response_model=Record)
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

@router.get("/", response_model=List[Record])
def get_records(session: Session = Depends(get_session), user: User = Depends(requires_role(["viewer", "analyst", "admin"]))):
    records = session.exec(select(Record)).all()
    return records

@router.put("/{record_id}", response_model=Record)
def update_record(record_id: int, updated_data: Record, session: Session = Depends(get_session), user: User = Depends(requires_role(["admin"]))):
    record = session.get(Record, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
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

@router.delete("/{record_id}")
def delete_record(record_id: int, session: Session = Depends(get_session), user: User = Depends(requires_role(["admin"]))):
    record = session.get(Record, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    session.delete(record)
    session.commit()
    return {"message": "Record deleted successfully"}
