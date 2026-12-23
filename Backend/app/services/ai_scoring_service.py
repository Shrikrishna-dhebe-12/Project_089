import json
import re

import httpx

from ..core.config import settings


def _fallback_score(job_title: str, job_description: str, profile: dict) -> dict:
    text = f"{job_title} {job_description}".lower()
    skills = profile.get("skills", [])
    skills = [str(skill) for skill in skills] if isinstance(skills, list) else []

    matching = [skill for skill in skills if skill.lower() in text]
    missing = [skill for skill in skills if skill.lower() not in text]

    score = min(10, max(1, round(1 + 9 * len(matching) / max(len(skills), 1))))

    return {
        "score": score,
        "reason": f"{len(matching)} of {len(skills)} profile skills matched.",
        "matching_skills": matching,
        "missing_skills": missing,
        "used_fallback": True,
    }


async def score_match(job_title: str, job_description: str, profile: dict) -> dict:
    fallback = _fallback_score(job_title, job_description, profile)

    if not settings.ai_api_key:
        return fallback

    prompt = f"""
Compare this candidate profile to the job.
Return JSON only with keys: score (integer 1-10), reason,
matching_skills (array of strings), missing_skills (array of strings).

PROFILE:
{json.dumps(profile)}

JOB TITLE:
{job_title}

JOB DESCRIPTION:
{job_description[:10000]}
"""

    try:
        async with httpx.AsyncClient(timeout=25) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                json={
                    "model": settings.ai_model,
                    "temperature": 0,
                    "response_format": {"type": "json_object"},
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            result = json.loads(content)

        score = int(result["score"])
        if not 1 <= score <= 10:
            return fallback

        return {
            "score": score,
            "reason": str(result["reason"]),
            "matching_skills": list(result["matching_skills"]),
            "missing_skills": list(result["missing_skills"]),
            "used_fallback": False,
        }
    except (httpx.HTTPError, KeyError, ValueError, TypeError, json.JSONDecodeError):
        return fallback


async def draft_pitch(job_title: str, company: str | None, profile: dict) -> dict:
    if not settings.ai_api_key:
        name = profile.get("name", "there")
        return {
            "pitch": (
                f"Hello, I’m {name}. I’m interested in the {job_title} role"
                f" at {company or 'your company'}. My experience and skills"
                " look relevant, and I’d welcome a conversation."
            ),
            "used_fallback": True,
        }

    prompt = (
        "Write a concise, honest 3-sentence outreach pitch for this candidate. "
        "Do not invent experience. Return only the pitch text.\n\n"
        f"Role: {job_title}\nCompany: {company or 'Not provided'}\n"
        f"Candidate profile: {json.dumps(profile)}"
    )

    try:
        async with httpx.AsyncClient(timeout=25) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                json={
                    "model": settings.ai_model,
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            response.raise_for_status()
            pitch = response.json()["choices"][0]["message"]["content"].strip()

        return {"pitch": pitch, "used_fallback": False}
    except (httpx.HTTPError, KeyError, TypeError):
        return {
            "pitch": f"I’m interested in the {job_title} role and would welcome a conversation.",
            "used_fallback": True,
        }