# SLAC SPOT Agent — Agent Guide

## What this project is
A Python framework for controlling a Boston Dynamics SPOT robot at SLAC.
REST API + LLM agent for autonomous inspection, teleoperation, and data collection.

## Stack
| Layer | Tech |
|---|---|
| Robot SDK | bosdyn-client, bosdyn-core, bosdyn-mission (gRPC) |
| API | FastAPI + Pydantic |
| Agent | LangChain + LangGraph |
| LLM | Ollama (local) or cloud provider |

## Repo layout
```
spot_agent/          Core SDK wrappers
  config.py          Settings from environment
  connection.py      Robot auth, lease management
  commands/          Mobility, arm, power
  perception/        Cameras, world objects
  autonomy/          GraphNav, missions
  agent/             LLM agent with SPOT tools

api/                 FastAPI REST server
  routes/            Endpoint groups (robot, movement, cameras, agent)
  models.py          Pydantic models

scripts/             Standalone utility scripts
data/                Runtime data (images, missions) — gitignored
```

## Key conventions
- All robot commands go through SpotConnection (spot_agent/connection.py)
- Mock mode when SPOT_IP is unset — returns synthetic data
- Lease acquired per-command, released immediately after
- All API routes return Pydantic models
