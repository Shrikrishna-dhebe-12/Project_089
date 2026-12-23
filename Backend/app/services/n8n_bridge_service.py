import httpx

from ..core.config import settings


async def trigger_scan() -> dict:
    if not settings.n8n_webhook_url:
        raise RuntimeError("N8N_WEBHOOK_URL is not configured")

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(settings.n8n_webhook_url)

    response.raise_for_status()
    try:
        return response.json()
    except ValueError:
        return {"status": "triggered"}