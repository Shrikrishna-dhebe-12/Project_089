from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db.session import get_db
from repositories.job_repository import (
    create_job,
    get_by_url_hash,
    get_job_stats,
    list_jobs,
)
from schemas.job_schema import IngestResult, JobIngest, JobList
from services.dedupe_service import create_url_hash

from db.session import get_db
from repositories.job_repository import (
    create_job,
    get_by_url_hash,
    get_job_stats,
    list_jobs,
)
from schemas.job_schema import IngestResult, JobIngest, JobList
from services.dedupe_service import create_url_hash

router = APIRouter(prefix="/jobs", tags=["jobs"])
router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/ingest", response_model=IngestResult)
def ingest_job(payload: JobIngest, db: Session = Depends(get_db)):
    url = str(payload.url)
    url_hash = create_url_hash(url)

    existing = get_by_url_hash(db, url_hash)
    if existing:
        return IngestResult(status="duplicate", job=existing, message="Job already exists")

    data = payload.model_dump(exclude={"url"})
    data["url"] = url

    try:
        job = create_job(db, data, url_hash)
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not save job") from exc

    return IngestResult(status="created", job=job, message="Job saved")


@router.post("/ingest", response_model=IngestResult)
def ingest_job(payload: JobIngest, db: Session = Depends(get_db)):
    url = str(payload.url)
    url_hash = create_url_hash(url)
    existing = get_by_url_hash(db, url_hash)

    if existing:
        return IngestResult(status="duplicate", job=existing, message="Already exists")

    data = payload.model_dump(exclude={"url"})
    data["url"] = url

    try:
        job = create_job(db, data, url_hash)
    except IntegrityError:
        db.rollback()
        existing = get_by_url_hash(db, url_hash)
        if existing:
            return IngestResult(status="duplicate", job=existing, message="Already exists")
        raise HTTPException(status_code=409, detail="Duplicate job")

    return IngestResult(status="created", job=job, message="Job saved")


@router.get("", response_model=JobList)
def get_jobs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = list_jobs(db, page, page_size)
    return JobList(items=items, total=total, page=page, page_size=page_size)


@router.get("", response_model=JobList)
def get_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = list_jobs(db, page, page_size)
    return JobList(items=items, total=total, page=page, page_size=page_size)


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    return get_job_stats(db)


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    return get_job_stats(db)