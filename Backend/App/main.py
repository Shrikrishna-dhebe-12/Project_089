from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.db.session import Base, engine
from app.models.job_model import Job  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    # For learning/local development. Use Alembic migrations in production.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "service": settings.app_name}