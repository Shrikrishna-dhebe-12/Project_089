from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class JobIngest(BaseModel):
    title: str = Field(min_length=2, max_length=300)
    company: str | None = Field(default=None, max_length=300)
    location: str | None = Field(default=None, max_length=300)
    url: HttpUrl
    description: str | None = None
    source: str | None = Field(default=None, max_length=100)


class JobRead(BaseModel):
    id: int
    title: str
    company: str | None
    location: str | None
    url: str
    description: str | None
    source: str | None
    match_score: int | None
    match_reason: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobList(BaseModel):
    items: list[JobRead]
    total: int
    page: int
    page_size: int


class IngestResult(BaseModel):
    status: str
    job: JobRead | None = None
    message: str