from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.job_model import Job


def get_by_url_hash(db: Session, url_hash: str) -> Job | None:
    statement = select(Job).where(Job.url_hash == url_hash)
    return db.scalar(statement)


def create_job(db: Session, job_data: dict, url_hash: str) -> Job:
    job = Job(**job_data, url_hash=url_hash)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def list_jobs(db: Session, page: int = 1, page_size: int = 20) -> tuple[list[Job], int]:
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)

    total = db.scalar(select(func.count()).select_from(Job)) or 0
    statement = (
        select(Job)
        .order_by(Job.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(db.scalars(statement).all()), total


def get_job_stats(db: Session) -> dict[str, int]:
    total_jobs = db.scalar(select(func.count()).select_from(Job)) or 0
    strong_matches = db.scalar(
        select(func.count()).select_from(Job).where(Job.match_score >= 8)
    ) or 0

    return {
        "total_jobs": total_jobs,
        "strong_matches": strong_matches,
    }