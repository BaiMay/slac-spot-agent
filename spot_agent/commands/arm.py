"""Arm control — stow, unstow, basic positioning (requires arm-equipped SPOT)."""
import logging
import time

from spot_agent.config import is_mock
from spot_agent.connection import get_command_client, lease_scope

logger = logging.getLogger(__name__)


def stow() -> dict:
    """Stow the arm to its carry position."""
    if is_mock():
        logger.info("[MOCK] Arm stow")
        return {"status": "stowed", "mock": True, "timestamp": time.time()}

    from bosdyn.client.robot_command import RobotCommandBuilder

    with lease_scope():
        cmd_client = get_command_client()
        cmd = RobotCommandBuilder.arm_stow_command()
        cmd_client.robot_command(cmd)
    logger.info("Arm stowed")
    return {"status": "stowed", "mock": False, "timestamp": time.time()}


def unstow() -> dict:
    """Unstow the arm to its ready position."""
    if is_mock():
        logger.info("[MOCK] Arm unstow")
        return {"status": "unstowed", "mock": True, "timestamp": time.time()}

    from bosdyn.client.robot_command import RobotCommandBuilder

    with lease_scope():
        cmd_client = get_command_client()
        cmd = RobotCommandBuilder.arm_ready_command()
        cmd_client.robot_command(cmd)
    logger.info("Arm unstowed")
    return {"status": "unstowed", "mock": False, "timestamp": time.time()}
