"""Mission endpoints — placeholder for Phase 2."""
from fastapi import APIRouter

router = APIRouter(prefix="/missions", tags=["missions"])


@router.get("")
def list_missions():
    return {"missions": [], "note": "Mission planning not yet implemented — Phase 2"}
