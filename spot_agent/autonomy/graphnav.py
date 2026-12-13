"""GraphNav — map upload, localization, and waypoint navigation.

Placeholder for Phase 2 implementation.
"""
import logging

logger = logging.getLogger(__name__)


def upload_map(map_path: str) -> dict:
    """Upload a GraphNav map to the robot."""
    raise NotImplementedError("GraphNav map upload — Phase 2")


def navigate_to(waypoint_id: str) -> dict:
    """Navigate to a named waypoint on the uploaded map."""
    raise NotImplementedError("GraphNav navigation — Phase 2")


def get_localization() -> dict:
    """Return the robot's current position on the map."""
    raise NotImplementedError("GraphNav localization — Phase 2")
