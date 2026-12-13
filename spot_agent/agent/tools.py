"""Agent tools that wrap SPOT SDK functions for LLM use."""
import json


def get_robot_status() -> str:
    """Get current robot status including battery, power state, and E-stop."""
    from spot_agent.connection import get_robot_state
    return json.dumps(get_robot_state())


def robot_power_on() -> str:
    """Power on the robot motors."""
    from spot_agent.commands.power import power_on
    return json.dumps(power_on())


def robot_power_off() -> str:
    """Power off the robot motors safely."""
    from spot_agent.commands.power import power_off
    return json.dumps(power_off())


def robot_estop() -> str:
    """Trigger emergency stop — robot will sit down and cut power."""
    from spot_agent.commands.power import estop_soft
    return json.dumps(estop_soft())


def robot_stand() -> str:
    """Make the robot stand up."""
    from spot_agent.commands.mobility import stand
    return json.dumps(stand())


def robot_sit() -> str:
    """Make the robot sit down."""
    from spot_agent.commands.mobility import sit
    return json.dumps(sit())


def robot_walk_forward(distance_m: float = 1.0, speed: float = 0.5) -> str:
    """Walk the robot forward a given distance in meters."""
    from spot_agent.commands.mobility import walk_forward
    return json.dumps(walk_forward(distance_m, speed))


def robot_turn(angle_deg: float = 90.0) -> str:
    """Turn the robot in place by a given angle in degrees (positive = left)."""
    from spot_agent.commands.mobility import turn
    return json.dumps(turn(angle_deg))


def capture_camera_image(source: str = "frontleft_fisheye_image") -> str:
    """Capture an image from the specified camera. Sources: frontleft_fisheye_image, frontright_fisheye_image, left_fisheye_image, right_fisheye_image, back_fisheye_image."""
    from spot_agent.perception.cameras import capture_image
    return json.dumps(capture_image(source))


def capture_all_cameras() -> str:
    """Capture images from all 5 cameras simultaneously."""
    from spot_agent.perception.cameras import capture_all
    return json.dumps(capture_all())


def set_robot_mode(mock: bool) -> str:
    """Toggle between mock mode (simulated) and real mode (live robot). Pass mock=true for mock, mock=false for real hardware."""
    from spot_agent.config import set_mock, is_mock, SPOT_IP
    if not mock and not SPOT_IP:
        return json.dumps({"error": "Cannot switch to real mode — SPOT_IP not configured in .env", "mock": True})
    set_mock(mock)
    return json.dumps({"mock": is_mock(), "spot_ip_configured": SPOT_IP is not None})


TOOLS = [
    get_robot_status,
    robot_power_on,
    robot_power_off,
    robot_estop,
    robot_stand,
    robot_sit,
    robot_walk_forward,
    robot_turn,
    capture_camera_image,
    capture_all_cameras,
    set_robot_mode,
]
