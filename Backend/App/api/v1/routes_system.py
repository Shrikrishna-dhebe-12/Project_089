from fastapi import APIRouter, HTTPException

from services.n8n_bridge_service import trigger_scan

from services.n8n_bridge_service import trigger_scan

router = APIRouter(tags=["system"])
router = APIRouter(tags=["system"])


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/webhook/trigger-scan")
async def start_scan():
    try:
        return await trigger_scan()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Could not trigger n8n scan") from exc


@router.post("/webhook/trigger-scan")
async def scan():
    try:
        return await trigger_scan()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="n8n scan trigger failed") from exc