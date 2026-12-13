"""Mobility commands — stand, sit, walk, turn."""
import logging
import time

from spot_agent.config import is_mock
from spot_agent.connection import get_robot, get_command_client, lease_scope, update_mock_state

logger = logging.getLogger(__name__)


def stand() -> dict:
    """Command the robot to stand up."""
    if is_mock():
        logger.info("[MOCK] Stand")
        update_mock_state(motor_state="standing")
        return {"status": "standing", "mock": True, "timestamp": time.time()}

    from bosdyn.client.robot_command import RobotCommandBuilder, blocking_stand

    with lease_scope():
        cmd_client = get_command_client()
        blocking_stand(cmd_client, timeout_sec=10)
    logger.info("Robot standing")
    return {"status": "standing", "mock": False, "timestamp": time.time()}


def sit() -> dict:
    """Command the robot to sit down safely."""
    if is_mock():
        logger.info("[MOCK] Sit")
        update_mock_state(motor_state="sitting")
        return {"status": "sitting", "mock": True, "timestamp": time.time()}

    from bosdyn.client.robot_command import RobotCommandBuilder

    with lease_scope():
        cmd_client = get_command_client()
        cmd = RobotCommandBuilder.synchro_sit_command()
        cmd_client.robot_command(cmd)
    logger.info("Robot sitting")
    return {"status": "sitting", "mock": False, "timestamp": time.time()}


def velocity_command(v_x: float, v_y: float, v_rot: float, duration: float = 2.0) -> dict:
    """Send a velocity command (m/s linear, rad/s rotation) for a given duration.

    Args:
        v_x: Forward/backward velocity in m/s (positive = forward)
        v_y: Left/right velocity in m/s (positive = left)
        v_rot: Rotational velocity in rad/s (positive = counter-clockwise)
        duration: How long to execute the command in seconds
    """
    if is_mock():
        logger.info("[MOCK] Velocity cmd: vx=%.2f vy=%.2f vrot=%.2f dur=%.1f", v_x, v_y, v_rot, duration)
        return {
            "status": "executed",
            "mock": True,
            "v_x": v_x, "v_y": v_y, "v_rot": v_rot,
            "duration": duration,
            "timestamp": time.time(),
        }

    from bosdyn.client.robot_command import RobotCommandBuilder
    from bosdyn.api import geometry_pb2

    with lease_scope():
        cmd_client = get_command_client()
        cmd = RobotCommandBuilder.synchro_velocity_command(
            v_x=v_x, v_y=v_y, v_rot=v_rot
        )
        end_time = time.time() + duration
        cmd_client.robot_command(
            cmd,
            end_time_secs=end_time,
        )
        time.sleep(duration)
    logger.info("Velocity command complete")
    return {
        "status": "executed",
        "mock": False,
        "v_x": v_x, "v_y": v_y, "v_rot": v_rot,
        "duration": duration,
        "timestamp": time.time(),
    }


def walk_forward(distance_m: float = 1.0, speed: float = 0.5) -> dict:
    """Walk forward a given distance at a given speed."""
    duration = distance_m / max(speed, 0.1)
    return velocity_command(v_x=speed, v_y=0, v_rot=0, duration=duration)


def turn(angle_deg: float, speed_deg_per_sec: float = 30.0) -> dict:
    """Turn in place by a given angle (positive = left)."""
    import math
    angle_rad = math.radians(angle_deg)
    speed_rad = math.radians(speed_deg_per_sec)
    duration = abs(angle_rad) / max(speed_rad, 0.01)
    sign = 1.0 if angle_rad >= 0 else -1.0
    return velocity_command(v_x=0, v_y=0, v_rot=sign * speed_rad, duration=duration)
