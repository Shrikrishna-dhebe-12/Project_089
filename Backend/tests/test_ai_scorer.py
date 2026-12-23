import asyncio

from app.services.ai_scoring_service import draft_pitch, score_match


def test_score_match_uses_keyword_fallback_without_api_key(monkeypatch):
    from app.services import ai_scoring_service

    monkeypatch.setattr(ai_scoring_service.settings, "ai_api_key", None)

    result = asyncio.run(
        score_match(
            "Python Backend Developer",
            "Build APIs using Python and FastAPI.",
            {"skills": ["Python", "FastAPI", "PostgreSQL"]},
        )
    )

    assert result["used_fallback"] is True
    assert result["score"] == 7
    assert "Python" in result["matching_skills"]
    assert "FastAPI" in result["matching_skills"]
    assert "PostgreSQL" in result["missing_skills"]


def test_pitch_uses_fallback_without_api_key(monkeypatch):
    from app.services import ai_scoring_service

    monkeypatch.setattr(ai_scoring_service.settings, "ai_api_key", None)

    result = asyncio.run(
        draft_pitch(
            "Python Backend Developer",
            "Example Co",
            {"name": "Harish"},
        )
    )

    assert result["used_fallback"] is True
    assert "Python Backend Developer" in result["pitch"]