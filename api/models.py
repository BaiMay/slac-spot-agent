"""Pydantic request/response models for the API."""
from pydantic import BaseModel


class RobotStatus(BaseModel):
    mock: bool
    timestamp: float
    battery_percentage: float | None
    estop_status: str
    power_state: str
    motor_state: str | None = None
    position: dict | None = None
    orientation: dict | None = None


class CommandResult(BaseModel):
    status: str
    mock: bool = False
    timestamp: float | None = None


class VelocityRequest(BaseModel):
    v_x: float = 0.0
    v_y: float = 0.0
    v_rot: float = 0.0
    duration: float = 2.0


class WalkRequest(BaseModel):
    distance_m: float = 1.0
    speed: float = 0.5


class TurnRequest(BaseModel):
    angle_deg: float = 90.0
    speed_deg_per_sec: float = 30.0


class CaptureRequest(BaseModel):
    source: str = "frontleft_fisheye_image"


class ImageResult(BaseModel):
    source: str
    path: str | None = None
    mock: bool = False
    timestamp: int | None = None
    error: str | None = None


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    actions_taken: list[str] = []
