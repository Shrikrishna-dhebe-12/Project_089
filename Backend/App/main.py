from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .db.session import Base, engine
from .models.job_model import Job
from .api.v1.routes_ai import router as ai_router
from .api.v1.routes_jobs import router as jobs_router
from .api.v1.routes_system import router as system_router

from api.v1.routes_ai import router as ai_router
from api.v1.routes_jobs import router as jobs_router
from api.v1.routes_system import router as system_router
from core.config import settings
from core.logging import configure_logging
from db.session import Base, engine
from models.job_model import Job

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Local MVP convenience. Use Alembic migrations for production.
    Base.metadata.create_all(bind=engine)
    yield


@asynccontextmanager
async def lifespan(app: FastAPI):

    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
app = FastAPI(title="JobRadar API", version="1.0.0")
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs_router, prefix="/api/v1")
app.include_router(ai_router, prefix="/api/v1")
app.include_router(system_router, prefix="/api/v1")

app.include_router(jobs_router, prefix="/api/v1")
app.include_router(ai_router, prefix="/api/v1")
app.include_router(system_router, prefix="/api/v1")


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "service": settings.app_name}