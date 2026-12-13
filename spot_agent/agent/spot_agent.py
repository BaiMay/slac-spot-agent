"""LLM-powered SPOT agent — takes natural language and executes robot commands."""
import json
import logging

from spot_agent.agent.prompts import SYSTEM_PROMPT
from spot_agent.agent.tools import TOOLS

logger = logging.getLogger(__name__)


async def chat(message: str) -> dict:
    """Process a natural language message and return the agent's reply.

    Uses Ollama via the OpenAI-compatible API. Falls back to a simple
    keyword-based dispatcher if the LLM is unavailable.
    """
    try:
        return await _llm_chat(message)
    except Exception as e:
        logger.warning("LLM unavailable (%s), falling back to keyword dispatch", e)
        return _keyword_dispatch(message)


async def _llm_chat(message: str) -> dict:
    """Call the LLM with tools for a ReAct-style agent loop."""
    from openai import AsyncOpenAI
    from spot_agent.config import OLLAMA_BASE_URL

    client = AsyncOpenAI(base_url=f"{OLLAMA_BASE_URL}/v1", api_key="ollama")

    tool_defs = []
    tool_map = {}
    for fn in TOOLS:
        name = fn.__name__
        tool_map[name] = fn
        params = {"type": "object", "properties": {}, "required": []}
        # Extract parameters from function annotations
        import inspect
        sig = inspect.signature(fn)
        for pname, param in sig.parameters.items():
            ptype = "string"
            if param.annotation == float:
                ptype = "number"
            elif param.annotation == int:
                ptype = "integer"
            props = {"type": ptype, "description": f"Parameter: {pname}"}
            if param.default != inspect.Parameter.empty:
                props["default"] = param.default
            params["properties"][pname] = props

        tool_defs.append({
            "type": "function",
            "function": {"name": name, "description": fn.__doc__ or name, "parameters": params},
        })

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": message},
    ]
    actions_taken = []

    for _ in range(5):
        resp = await client.chat.completions.create(
            model="gpt-oss:latest",
            messages=messages,
            tools=tool_defs if tool_defs else None,
        )
        choice = resp.choices[0]

        if choice.finish_reason == "tool_calls" or choice.message.tool_calls:
            messages.append(choice.message)
            for tc in choice.message.tool_calls:
                fn = tool_map.get(tc.function.name)
                if fn is None:
                    result = json.dumps({"error": f"Unknown tool: {tc.function.name}"})
                else:
                    try:
                        args = json.loads(tc.function.arguments) if tc.function.arguments else {}
                        result = fn(**args)
                        actions_taken.append(tc.function.name)
                    except Exception as e:
                        result = json.dumps({"error": str(e)})
                messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
            continue

        return {"reply": choice.message.content or "", "actions_taken": actions_taken}

    return {"reply": "Agent loop exhausted max iterations.", "actions_taken": actions_taken}


def _keyword_dispatch(message: str) -> dict:
    """Simple keyword-based fallback when LLM is unavailable."""
    msg = message.lower()
    actions = []

    if "status" in msg:
        from spot_agent.connection import get_robot_state
        state = get_robot_state()
        return {"reply": f"Robot status: {json.dumps(state, indent=2)}", "actions_taken": ["get_robot_status"]}

    if "stand" in msg:
        from spot_agent.commands.mobility import stand
        result = stand()
        return {"reply": f"Stand command: {result['status']}", "actions_taken": ["robot_stand"]}

    if "sit" in msg:
        from spot_agent.commands.mobility import sit
        result = sit()
        return {"reply": f"Sit command: {result['status']}", "actions_taken": ["robot_sit"]}

    if any(w in msg for w in ["photo", "image", "capture", "look", "see", "inspect"]):
        from spot_agent.perception.cameras import capture_all
        results = capture_all()
        paths = [r.get("path", "?") for r in results if "path" in r]
        return {"reply": f"Captured {len(paths)} images: {paths}", "actions_taken": ["capture_all_cameras"]}

    return {"reply": "I can help with: status, stand, sit, walk, turn, capture images. What would you like to do?", "actions_taken": []}
