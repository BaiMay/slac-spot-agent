"""Robot status, power, E-stop, and mode toggle endpoints."""
from fastapi import APIRouter
from pydantic import BaseModel

from spot_agent.connection import get_robot_state
from spot_agent.commands.power import power_on, power_off, estop_soft
from spot_agent.config import is_mock, set_mock, clear_mock_override, SPOT_IP

router = APIRouter(prefix="/robot", tags=["robot"])


@router.get("/status")
def status():
    return get_robot_state()


@router.post("/power-on")
def robot_power_on():
    return power_on()


@router.post("/power-off")
def robot_power_off():
    return power_off()


@router.post("/estop")
def robot_estop():
    return estop_soft()


class ModeRequest(BaseModel):
    mock: bool | None = None


@router.post("/mode")
def set_mode(body: ModeRequest):
    """Toggle mock/real mode. Pass {"mock": true} or {"mock": false}.
    Pass {"mock": null} to reset to auto-detect based on SPOT_IP."""
    if body.mock is None:
        clear_mock_override()
    else:
        if not body.mock and not SPOT_IP:
            return {"error": "Cannot switch to real mode — SPOT_IP not configured in .env", "mock": True}
        set_mock(body.mock)
    return {"mock": is_mock(), "spot_ip_configured": SPOT_IP is not None}


@router.get("/mode")
def get_mode():
    return {"mock": is_mock(), "spot_ip_configured": SPOT_IP is not None}
