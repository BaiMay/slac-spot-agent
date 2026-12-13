"""FastAPI application — REST API for controlling SPOT robot."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.routes import robot, movement, cameras, missions, agent

STATIC_DIR = Path(__file__).parents[1] / "frontend" / "static"

app = FastAPI(title="SLAC SPOT Agent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^http://localhost:\d+$",
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(robot.router)
app.include_router(movement.router)
app.include_router(cameras.router)
app.include_router(missions.router)
app.include_router(agent.router)


@app.get("/health")
def health():
    from spot_agent.config import (
        is_mock, LLM_PROVIDER,
        OLLAMA_MODEL, OPENAI_MODEL, ANTHROPIC_MODEL,
    )
    model_map = {"ollama": OLLAMA_MODEL, "openai": OPENAI_MODEL, "anthropic": ANTHROPIC_MODEL}
    return {
        "status": "ok",
        "version": "0.1.0",
        "mock_mode": is_mock(),
        "llm_provider": LLM_PROVIDER,
        "llm_model": model_map.get(LLM_PROVIDER, "unknown"),
    }


@app.get("/")
def serve_ui():
    return FileResponse(STATIC_DIR / "index.html")
