"""Scheduled data collection — capture images on a timer.

Placeholder for Phase 2 implementation.
"""
import logging

logger = logging.getLogger(__name__)


def start_collection(interval_sec: float = 60.0, sources: list[str] | None = None) -> dict:
    """Start periodic image capture at the given interval."""
    raise NotImplementedError("Data collection — Phase 2")


def stop_collection() -> dict:
    """Stop periodic image capture."""
    raise NotImplementedError("Data collection — Phase 2")
