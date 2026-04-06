from typing import List
from fastapi import Depends, HTTPException, Header
from sqlmodel import Session
from app.database import get_session
from app.models.user import User

def get_current_user(user_id: int = Header(..., description="Input the user id"), session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    if not user.active:
        raise HTTPException(status_code=403, detail="User account is inactive")
    return user

def requires_role(allowed: List[str]):
    def role_check(user: User = Depends(get_current_user)):
        role = user.role.lower()
        if role not in allowed:
            raise HTTPException(status_code=403, detail=f"Requires one of the following roles: {allowed}")
        return user
    return role_check
