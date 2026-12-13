"""Camera image capture from SPOT's 5 camera pairs."""
import io
import logging
import time
from pathlib import Path

from PIL import Image

from spot_agent.config import is_mock, IMAGES_DIR
from spot_agent.connection import get_image_client

logger = logging.getLogger(__name__)

CAMERA_SOURCES = [
    "frontleft_fisheye_image",
    "frontright_fisheye_image",
    "left_fisheye_image",
    "right_fisheye_image",
    "back_fisheye_image",
]


def _mock_image(name: str) -> Image.Image:
    """Generate a placeholder image for mock mode."""
    img = Image.new("RGB", (640, 480), color=(40, 40, 60))
    return img


def capture_image(source: str = "frontleft_fisheye_image") -> dict:
    """Capture a single image from the specified camera source.

    Returns dict with 'path' to saved JPEG and metadata.
    """
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    ts = int(time.time())
    filename = f"{source}_{ts}.jpg"
    filepath = IMAGES_DIR / filename

    if is_mock():
        img = _mock_image(source)
        img.save(filepath, "JPEG")
        logger.info("[MOCK] Captured %s", source)
        return {
            "source": source,
            "path": str(filepath),
            "mock": True,
            "timestamp": ts,
        }

    image_client = get_image_client()
    from bosdyn.api import image_pb2

    image_responses = image_client.get_image_from_sources([source])
    if not image_responses:
        raise RuntimeError(f"No image returned from {source}")

    image_response = image_responses[0]
    img = Image.open(io.BytesIO(image_response.shot.image.data))
    img.save(filepath, "JPEG")
    logger.info("Captured %s → %s", source, filepath)
    return {
        "source": source,
        "path": str(filepath),
        "mock": False,
        "timestamp": ts,
    }


def capture_all() -> list[dict]:
    """Capture images from all 5 camera sources."""
    results = []
    for src in CAMERA_SOURCES:
        try:
            results.append(capture_image(src))
        except Exception as e:
            logger.error("Failed to capture %s: %s", src, e)
            results.append({"source": src, "error": str(e)})
    return results


def list_sources() -> list[str]:
    """Return available camera source names."""
    return list(CAMERA_SOURCES)
