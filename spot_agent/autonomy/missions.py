"""Mission planning and execution.

Placeholder for Phase 2 implementation.
"""
import logging

logger = logging.getLogger(__name__)


def create_mission(name: str, waypoints: list[str]) -> dict:
    """Create a patrol mission from a list of waypoint IDs."""
    raise NotImplementedError("Mission creation — Phase 2")


def run_mission(mission_id: str) -> dict:
    """Execute a previously created mission."""
    raise NotImplementedError("Mission execution — Phase 2")
