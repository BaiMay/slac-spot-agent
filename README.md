# SLAC SPOT Agent

A general-purpose agent framework for controlling a Boston Dynamics SPOT robot at SLAC National Accelerator Laboratory. Supports autonomous inspection, remote control via REST API, and LLM-powered natural language commands.

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/BaiMay/slac-spot-agent.git
cd slac-spot-agent
```

### 2. Set up Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure (optional)

```bash
cp .env.example .env
```

Edit `.env` with your SPOT robot credentials:

```
SPOT_IP=192.168.80.3
SPOT_USERNAME=admin
SPOT_PASSWORD=your_robot_password
```

Without a `.env` file the app runs in **mock mode** — no robot needed. You can explore the full UI and agent with synthetic data.

### 4. Launch

```bash
python launch.py
```

This starts the FastAPI server and opens the control panel in your browser. You'll see:
- **Left panel** — Robot status, power and movement controls
- **Center** — Chat interface for natural language commands via the LLM agent
- **Right panel** — Camera feed grid

## Architecture

- **spot_agent/** — Core SDK wrappers: connection management, mobility, arm, power, cameras, autonomy
- **api/** — FastAPI REST server for robot control and LLM agent chat
- **scripts/** — Standalone utility scripts for quick tasks
- **data/** — Runtime storage for captured images and mission logs

## Mock Mode

When `SPOT_IP` is not set or the robot is unreachable, all modules return mock data. This allows API and agent development without hardware.

## License

This project uses the Boston Dynamics Spot SDK, which is licensed for use exclusively with Boston Dynamics hardware. See the [Spot SDK License](https://github.com/boston-dynamics/spot-sdk/blob/master/LICENSE).
