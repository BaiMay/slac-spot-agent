"""Power and E-stop management."""
import logging
import time

from spot_agent.config import is_mock
from spot_agent.connection import get_robot, lease_scope, update_mock_state

logger = logging.getLogger(__name__)


def power_on() -> dict:
    """Power on the robot motors. Returns status dict."""
    if is_mock():
        logger.info("[MOCK] Power on")
        update_mock_state(power_state="on", motor_state="on")
        return {"status": "powered_on", "mock": True, "timestamp": time.time()}

    import bosdyn.client.power

    robot = get_robot()
    with lease_scope():
        robot.power_on(timeout_sec=20)
        assert robot.is_powered_on(), "Failed to power on"
    logger.info("Robot powered on")
    return {"status": "powered_on", "mock": False, "timestamp": time.time()}


def power_off(cut_immediately: bool = False) -> dict:
    """Power off the robot motors safely."""
    if is_mock():
        logger.info("[MOCK] Power off")
        update_mock_state(power_state="off", motor_state="off")
        return {"status": "powered_off", "mock": True, "timestamp": time.time()}

    import bosdyn.client.power

    robot = get_robot()
    with lease_scope():
        robot.power_off(cut_immediately=cut_immediately, timeout_sec=20)
    logger.info("Robot powered off")
    return {"status": "powered_off", "mock": False, "timestamp": time.time()}


def estop_soft() -> dict:
    """Trigger a soft E-stop (robot will gently sit down then cut power)."""
    if is_mock():
        logger.info("[MOCK] E-stop triggered")
        update_mock_state(power_state="off", motor_state="off", estop_status="estopped")
        return {"status": "estopped", "mock": True}

    import bosdyn.client.estop

    robot = get_robot()
    estop_client = robot.ensure_client(bosdyn.client.estop.EstopClient.default_service_name)
    endpoint = bosdyn.client.estop.EstopEndpoint(estop_client, "slac-spot-agent", 9.0)
    endpoint.force_simple_setup()
    endpoint.stop()
    logger.warning("E-stop triggered")
    return {"status": "estopped", "mock": False}
