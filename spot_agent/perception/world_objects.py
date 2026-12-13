"""World object detection — fiducials, doors, etc."""
import logging
import time

from spot_agent.config import is_mock
from spot_agent.connection import get_robot

logger = logging.getLogger(__name__)


def get_world_objects() -> list[dict]:
    """Return detected world objects (fiducials, etc.)."""
    if is_mock():
        return [
            {"type": "fiducial", "id": 1, "position": {"x": 2.0, "y": 0.0, "z": 0.5}, "mock": True},
            {"type": "fiducial", "id": 2, "position": {"x": 5.0, "y": 1.0, "z": 0.5}, "mock": True},
        ]

    from bosdyn.client.world_object import WorldObjectClient

    robot = get_robot()
    world_object_client = robot.ensure_client(WorldObjectClient.default_service_name)
    world_objects = world_object_client.list_world_objects().world_objects

    results = []
    for obj in world_objects:
        results.append({
            "type": str(obj.DESCRIPTOR.name),
            "id": obj.id,
            "name": obj.name if obj.name else None,
            "timestamp": time.time(),
        })
    return results
