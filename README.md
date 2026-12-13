# SLAC SPOT Agent

A general-purpose agent framework for controlling a Boston Dynamics SPOT robot at SLAC National Accelerator Laboratory. Supports autonomous inspection, remote control via REST API, and LLM-powered natural language commands.

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit with your SPOT robot IP and credentials
python scripts/connect_test.py
uvicorn api.main:app --reload --port 8080
```

## Architecture

- **spot_agent/** — Core SDK wrappers: connection management, mobility, arm, power, cameras, autonomy
- **api/** — FastAPI REST server for robot control and LLM agent chat
- **scripts/** — Standalone utility scripts for quick tasks
- **data/** — Runtime storage for captured images and mission logs

## Mock Mode

When `SPOT_IP` is not set or the robot is unreachable, all modules return mock data. This allows API and agent development without hardware.

## License

This project uses the Boston Dynamics Spot SDK, which is licensed for use exclusively with Boston Dynamics hardware. See the [Spot SDK License](https://github.com/boston-dynamics/spot-sdk/blob/master/LICENSE).
