from fastapi import FastAPI
from app.database import create_db
from app.routers import users, records, dashboard

app = FastAPI(title="Fintech Dashboard API")

@app.on_event("startup")
def on_startup():
    create_db()

@app.get("/")
def get_health():
    return {"status": "Backend Working"}

app.include_router(users.router)
app.include_router(records.router)
app.include_router(dashboard.router)