"""LLM agent chat endpoint."""
from fastapi import APIRouter

from api.models import ChatRequest, ChatResponse
from spot_agent.agent.spot_agent import chat

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/chat", response_model=ChatResponse)
async def agent_chat(body: ChatRequest):
    result = await chat(body.message)
    return ChatResponse(**result)
