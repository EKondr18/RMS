from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app import models  # noqa: F401 ensures all models are registered before create_all
from app.api import flights, stands, checkin, milestones, gates, gfm, staff, auth

app = FastAPI(title="RMS - Airport Resource Management System", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(flights.router)
app.include_router(stands.router)
app.include_router(checkin.router)
app.include_router(milestones.router)
app.include_router(milestones.catalog_router)
app.include_router(gates.router)
app.include_router(gfm.router)
app.include_router(staff.router)
