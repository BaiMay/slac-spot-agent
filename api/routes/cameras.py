"""Camera capture endpoints."""
from fastapi import APIRouter
from fastapi.responses import FileResponse
from pathlib import Path

from api.models import CaptureRequest
from spot_agent.perception.cameras import capture_image, capture_all, list_sources

router = APIRouter(prefix="/cameras", tags=["cameras"])


@router.get("/sources")
def get_sources():
    return {"sources": list_sources()}


@router.post("/capture")
def capture(body: CaptureRequest):
    return capture_image(body.source)


@router.post("/capture-all")
def capture_all_cameras():
    return {"images": capture_all()}


@router.get("/image/{filename}")
def get_image(filename: str):
    from spot_agent.config import IMAGES_DIR
    path = IMAGES_DIR / filename
    if not path.exists():
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(str(path), media_type="image/jpeg")
