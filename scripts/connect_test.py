#!/usr/bin/env python3
"""Verify SPOT robot connection or confirm mock mode."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from spot_agent.config import SPOT_IP, is_mock
from spot_agent.connection import get_robot_state


def main():
    if is_mock():
        print("SPOT_IP not set — running in MOCK MODE")
        print("All commands will return synthetic data.\n")
    else:
        print(f"Connecting to SPOT at {SPOT_IP}...")

    state = get_robot_state()

    print("Robot State:")
    for k, v in state.items():
        print(f"  {k}: {v}")

    if state.get("mock"):
        print("\n✓ Mock mode working. Set SPOT_IP in .env to connect to real hardware.")
    else:
        print(f"\n✓ Connected to SPOT at {SPOT_IP}")
        print(f"  Battery: {state.get('battery_percentage')}%")


if __name__ == "__main__":
    main()
