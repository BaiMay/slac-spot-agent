"""Robot connection, authentication, and lease management.

SpotConnection is the single entry point for all robot interactions.
In mock mode (SPOT_IP not set), all methods return synthetic data.
"""
from __future__ import annotations

import logging
import time
from contextlib import contextmanager
from typing import Generator

from spot_agent.config import SPOT_IP, SPOT_USERNAME, SPOT_PASSWORD, is_mock

logger = logging.getLogger(__name__)

_robot = None
_lease_client = None

_mock_state = {
    "power_state": "on",
    "motor_state": "off",
    "estop_status": "not_estopped",
}


def update_mock_state(**kwargs):
    """Update mock robot state (called by command modules in mock mode)."""
    _mock_state.update(kwargs)


def _get_robot():
    """Lazy-initialize the robot SDK client."""
    global _robot
    if _robot is not None:
        return _robot
    if is_mock():
        return None

    import bosdyn.client
    from bosdyn.client import create_standard_sdk

    sdk = create_standard_sdk("slac-spot-agent")
    _robot = sdk.create_robot(SPOT_IP)
    _robot.authenticate(SPOT_USERNAME, SPOT_PASSWORD)
    _robot.time_sync.wait_for_sync()
    logger.info("Connected to SPOT at %s", SPOT_IP)
    return _robot


def get_robot():
    """Return the authenticated robot client, or None in mock mode."""
    return _get_robot()


@contextmanager
def lease_scope() -> Generator:
    """Acquire a body lease for the duration of the context, then return it.

    In mock mode, yields None.
    """
    if is_mock():
        yield None
        return

    import bosdyn.client.lease

    robot = get_robot()
    lease_client = robot.ensure_client(bosdyn.client.lease.LeaseClient.default_service_name)
    lease_keep_alive = bosdyn.client.lease.LeaseKeepAlive(lease_client, must_acquire=True)
    try:
        yield lease_client
    finally:
        lease_keep_alive.shutdown()


def get_robot_state() -> dict:
    """Return current robot state as a dict. Mock-safe."""
    if is_mock():
        return {
            "mock": True,
            "timestamp": time.time(),
            "battery_percentage": 85.0,
            "estop_status": _mock_state["estop_status"],
            "power_state": _mock_state["power_state"],
            "motor_state": _mock_state["motor_state"],
            "position": {"x": 0.0, "y": 0.0, "z": 0.0},
            "orientation": {"roll": 0.0, "pitch": 0.0, "yaw": 0.0},
        }

    import bosdyn.client.robot_state

    robot = get_robot()
    state_client = robot.ensure_client(
        bosdyn.client.robot_state.RobotStateClient.default_service_name
    )
    state = state_client.get_robot_state()
    power = state.power_state
    battery = power.locomotion_charge_percentage.value if power.locomotion_charge_percentage else None

    return {
        "mock": False,
        "timestamp": time.time(),
        "battery_percentage": battery,
        "estop_status": str(state.estop_states[0].state) if state.estop_states else "unknown",
        "power_state": str(power.motor_power_state),
        "position": None,
        "orientation": None,
    }


def get_image_client():
    """Return the image client, or None in mock mode."""
    if is_mock():
        return None
    import bosdyn.client.image
    robot = get_robot()
    return robot.ensure_client(bosdyn.client.image.ImageClient.default_service_name)


def get_command_client():
    """Return the robot command client, or None in mock mode."""
    if is_mock():
        return None
    import bosdyn.client.robot_command
    robot = get_robot()
    return robot.ensure_client(
        bosdyn.client.robot_command.RobotCommandClient.default_service_name
    )
