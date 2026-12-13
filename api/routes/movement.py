"""Movement command endpoints."""
from fastapi import APIRouter

from api.models import VelocityRequest, WalkRequest, TurnRequest
from spot_agent.commands.mobility import stand, sit, velocity_command, walk_forward, turn

router = APIRouter(prefix="/movement", tags=["movement"])


@router.post("/stand")
def cmd_stand():
    return stand()


@router.post("/sit")
def cmd_sit():
    return sit()


@router.post("/velocity")
def cmd_velocity(body: VelocityRequest):
    return velocity_command(body.v_x, body.v_y, body.v_rot, body.duration)


@router.post("/walk")
def cmd_walk(body: WalkRequest):
    return walk_forward(body.distance_m, body.speed)


@router.post("/turn")
def cmd_turn(body: TurnRequest):
    return turn(body.angle_deg, body.speed_deg_per_sec)
