from fastapi import APIRouter

from schemas.ai_schema import (
    DraftPitchRequest,
    DraftPitchResponse,
    MatchScoreRequest,
    MatchScoreResponse,
)

from schemas.schemaAi import (
    DraftPitchRequest,
    DraftPitchResponse,
    MatchScoreRequest,
    MatchScoreResponse,
)
from services.ai_scoring_service import draft_pitch, score_match
from services.ai_scoring_service import draft_pitch, score_match

router = APIRouter(prefix="/ai", tags=["AI"])
router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/score-match", response_model=MatchScoreResponse)
async def score_job(payload: MatchScoreRequest):
    return await score_match(
        payload.job_title,
        payload.job_description,
        payload.resume_profile,
    )


@router.post("/score-match", response_model=MatchScoreResponse)
async def score(payload: MatchScoreRequest):
    return await score_match(
        payload.job_title,
        payload.job_description,
        payload.resume_profile,
    )


@router.post("/draft-pitch", response_model=DraftPitchResponse)
async def create_pitch(payload: DraftPitchRequest):
    return await draft_pitch(
        payload.job_title,
        payload.company,
        payload.resume_profile,
    )


@router.post("/draft-pitch", response_model=DraftPitchResponse)
async def pitch(payload: DraftPitchRequest):
    return await draft_pitch(
        payload.job_title,
        payload.company,
        payload.resume_profile,
    )