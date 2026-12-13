# SLAC SPOT Agent — Development Log

## Session: December 5-6, 2026

### Project Genesis
Created a general-purpose agent framework for controlling a Boston Dynamics SPOT robot at SLAC National Accelerator Laboratory. The project was set up at `/Users/mbai/Code/slac-spot-agent/`.

### Research Phase
- Studied the [Boston Dynamics spot-sdk](https://github.com/boston-dynamics/spot-sdk) (v5.2.0)
- SDK is proprietary — licensed exclusively for use with Boston Dynamics hardware
- Key packages: `bosdyn-client`, `bosdyn-core`, `bosdyn-mission` (all gRPC-based)
- SDK concepts: service-based architecture, lease system for safe multi-client control, GraphNav for autonomous navigation, image services for perception
- Developer docs at dev.bostondynamics.com

### Architecture Decisions
- **Mock mode**: When `SPOT_IP` is not set, all modules return synthetic data — allows full API and agent development without hardware
- **Lease safety**: All command modules acquire and release leases per-command via a `lease_scope()` context manager
- **LLM agent**: Uses Ollama `gpt-oss` (local 20.9B reasoning model) with OpenAI-compatible tool calling. Falls back to keyword dispatch if LLM is unavailable.
- **SLAC context**: Agent prompt includes SLAC-specific vocabulary (LCLS, SSRL, FACET, etc.) and safety guidelines

### What Was Built (Phase 1)
1. **Core modules** — `config.py` (env settings), `connection.py` (robot auth + lease management)
2. **Command modules** — `mobility.py` (stand/sit/walk/turn/velocity), `power.py` (on/off/estop), `arm.py` (stow/unstow)
3. **Perception** — `cameras.py` (capture from 5 fisheye cameras), `world_objects.py` (fiducial detection)
4. **FastAPI REST server** — Endpoints for robot status, movement, cameras, and LLM agent chat
5. **LLM Agent** — 10 tools wrapping SPOT SDK functions, system prompt with SLAC context, ReAct-style tool-calling loop
6. **Autonomy stubs** — GraphNav, missions, data collection (Phase 2)

### Testing Results
- `python scripts/connect_test.py` — Mock mode confirmed working
- `uvicorn api.main:app --port 8080` — All API endpoints returning correct mock data
- `POST /agent/chat {"message": "What is the robot status?"}` — Agent successfully called `get_robot_status` tool and returned formatted response:
  - Battery: 85%, Power: ON, Motors: OFF, E-stop: not engaged
  - Position: (0,0,0), Orientation: (0,0,0)

### Dependencies Installed
- bosdyn-client, bosdyn-core, bosdyn-mission (Boston Dynamics SDK)
- FastAPI, uvicorn, pydantic (API server)
- Pillow (image handling)
- openai (Ollama-compatible client for agent)
- python-dotenv (env config)

### Next Steps
- [ ] Build graphic control panel UI
- [ ] Connect to real SPOT hardware (need IP + credentials in .env)
- [ ] Implement GraphNav map upload and waypoint navigation
- [ ] Add mission planning and scheduled patrols
- [ ] Add camera stream (live video, not just snapshots)
- [ ] Web frontend for remote teleoperation

 Conversation log saved to /Users/mbai/Code/slac-spot-agent/CONVERSATION_LOG.md

  Control panel UI at frontend/static/index.html — a dark-themed single-page app with three columns:
  - Left — Robot status display, power buttons (On/Off/E-Stop), movement buttons (Stand, Sit, Walk, Turn)
  - Center — Chat interface for the LLM agent (type natural language commands)
  - Right — Camera feed grid (5 cameras, click "Capture All" to populate)

  To launch from the terminal:
  cd /Users/mbai/Code/slac-spot-agent
  source .venv/bin/activate
  python launch.py

 cd /Users/mbai/Code/slac-spot-agent
  nano .env

  SPOT_IP=192.168.80.3
  SPOT_USERNAME=admin
  SPOT_PASSWORD=your_robot_password

  Then restart:
  python launch.py
  
  That's it. The app detects SPOT_IP is set, is_mock() returns False, and all commands go through the real Boston Dynamics SDK. The header badge will switch from "MOCK MODE"
  (amber) to "CONNECTED" (green).

  The key line is in spot_agent/config.py:
  MOCK_MODE = SPOT_IP is None

  No SPOT_IP in .env = mock mode. Set it = real mode. Every module checks this before deciding whether to call the SDK or return synthetic data.

## Session: December 13, 2026

### GitHub Setup

Set up GitHub repository to share development with the team.

#### Steps taken:
1. **Installed GitHub CLI** — `brew install gh`
2. **Authentication** — Created a Personal Access Token (classic) on GitHub with scopes: `repo`, `admin:org`, `workflow`
   - Token is managed at: https://github.com/settings/tokens
   - Logged in via: `echo <token> | gh auth login --with-token`
3. **Initial commit** — Committed all 38 files (core SDK wrappers, API server, LLM agent, frontend, launch script)
4. **Created public repo** — `gh repo create slac-spot-agent --public --source=. --remote=origin --push`

#### Result:
- Repository live at: **https://github.com/BaiMay/slac-spot-agent**
- Branch `master` pushed to origin

#### Adding team collaborators:
- Go to: https://github.com/BaiMay/slac-spot-agent/settings/access
- Click **"Add people"** and enter teammates' GitHub usernames
- Each collaborator gets their own role (read, write, or admin)

#### Notes:
- Personal Access Tokens are under **Settings > Developer settings > Personal access tokens > Tokens (classic)** — no need to join the GitHub Developer Program
- Scopes control what the *token holder* can do from CLI, not team permissions
- Team permissions are managed separately via repo Settings > Collaborators
- Tokens should be treated like passwords — revoke and regenerate if exposed