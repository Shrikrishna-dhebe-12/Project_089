from pydantic import BaseModel, Field


class MatchScoreRequest(BaseModel):
    job_title: str = Field(min_length=2, max_length=300)
    job_description: str = Field(min_length=10)
    resume_profile: dict[str, object]


class MatchScoreResponse(BaseModel):
    score: int = Field(ge=1, le=10)
    reason: str
    matching_skills: list[str]
    missing_skills: list[str]
    used_fallback: bool = False


class DraftPitchRequest(BaseModel):
    job_title: str = Field(min_length=2, max_length=300)
    company: str | None = None
    resume_profile: dict[str, object]


class DraftPitchResponse(BaseModel):
    pitch: str
    used_fallback: bool = False
