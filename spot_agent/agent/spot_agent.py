"""LLM-powered SPOT agent — takes natural language and executes robot commands."""
import inspect
import json
import logging

from spot_agent.agent.prompts import SYSTEM_PROMPT
from spot_agent.agent.tools import TOOLS

logger = logging.getLogger(__name__)

MAX_ITERATIONS = 5


def _build_tool_map():
    """Build name→function map and OpenAI-format tool definitions."""
    tool_map = {}
    tool_defs = []
    for fn in TOOLS:
        name = fn.__name__
        tool_map[name] = fn
        params = {"type": "object", "properties": {}, "required": []}
        sig = inspect.signature(fn)
        for pname, param in sig.parameters.items():
            ptype = "string"
            if param.annotation == float:
                ptype = "number"
            elif param.annotation == int:
                ptype = "integer"
            elif param.annotation == bool:
                ptype = "boolean"
            props = {"type": ptype, "description": f"Parameter: {pname}"}
            if param.default != inspect.Parameter.empty:
                props["default"] = param.default
            else:
                params["required"].append(pname)
            params["properties"][pname] = props
        tool_defs.append({
            "type": "function",
            "function": {"name": name, "description": fn.__doc__ or name, "parameters": params},
        })
    return tool_map, tool_defs


def _execute_tool(tool_map, name, arguments):
    """Run a tool by name and return the JSON result string."""
    fn = tool_map.get(name)
    if fn is None:
        return json.dumps({"error": f"Unknown tool: {name}"})
    try:
        args = json.loads(arguments) if arguments else {}
        return fn(**args)
    except Exception as e:
        return json.dumps({"error": str(e)})


async def chat(message: str) -> dict:
    """Process a natural language message and return the agent's reply."""
    try:
        return await _llm_chat(message)
    except Exception as e:
        logger.warning("LLM unavailable (%s), falling back to keyword dispatch", e)
        return _keyword_dispatch(message)


async def _llm_chat(message: str) -> dict:
    """Route to the configured LLM provider."""
    from spot_agent.config import LLM_PROVIDER

    if LLM_PROVIDER == "anthropic":
        return await _anthropic_chat(message)
    else:
        return await _openai_chat(message)


async def _openai_chat(message: str) -> dict:
    """OpenAI-compatible chat — works with Ollama, OpenAI, Stanford/SLAC gateways."""
    from openai import AsyncOpenAI
    from spot_agent.config import (
        LLM_PROVIDER, OLLAMA_BASE_URL, OLLAMA_MODEL,
        OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL,
    )

    if LLM_PROVIDER == "openai":
        kwargs = {"api_key": OPENAI_API_KEY}
        if OPENAI_BASE_URL:
            kwargs["base_url"] = OPENAI_BASE_URL
        model = OPENAI_MODEL
    else:
        kwargs = {"base_url": f"{OLLAMA_BASE_URL}/v1", "api_key": "ollama"}
        model = OLLAMA_MODEL

    client = AsyncOpenAI(**kwargs)
    tool_map, tool_defs = _build_tool_map()

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": message},
    ]
    actions_taken = []

    for _ in range(MAX_ITERATIONS):
        resp = await client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tool_defs if tool_defs else None,
        )
        choice = resp.choices[0]

        if choice.finish_reason == "tool_calls" or choice.message.tool_calls:
            messages.append(choice.message)
            for tc in choice.message.tool_calls:
                result = _execute_tool(tool_map, tc.function.name, tc.function.arguments)
                if tc.function.name in tool_map:
                    actions_taken.append(tc.function.name)
                messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
            continue

        return {"reply": choice.message.content or "", "actions_taken": actions_taken}

    return {"reply": "Agent loop exhausted max iterations.", "actions_taken": actions_taken}


async def _anthropic_chat(message: str) -> dict:
    """Anthropic Claude chat with native tool use."""
    from anthropic import AsyncAnthropic
    from spot_agent.config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL

    client = AsyncAnthropic(api_key=ANTHROPIC_API_KEY)
    tool_map, openai_defs = _build_tool_map()

    anthropic_tools = []
    for td in openai_defs:
        f = td["function"]
        anthropic_tools.append({
            "name": f["name"],
            "description": f["description"],
            "input_schema": f["parameters"],
        })

    messages = [{"role": "user", "content": message}]
    actions_taken = []

    for _ in range(MAX_ITERATIONS):
        resp = await client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=messages,
            tools=anthropic_tools,
        )

        if resp.stop_reason != "tool_use":
            text = "".join(b.text for b in resp.content if b.type == "text")
            return {"reply": text, "actions_taken": actions_taken}

        tool_results = []
        for block in resp.content:
            if block.type == "tool_use":
                result = _execute_tool(tool_map, block.name, json.dumps(block.input))
                if block.name in tool_map:
                    actions_taken.append(block.name)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })

        messages.append({"role": "assistant", "content": resp.content})
        messages.append({"role": "user", "content": tool_results})

    return {"reply": "Agent loop exhausted max iterations.", "actions_taken": actions_taken}


def _keyword_dispatch(message: str) -> dict:
    """Simple keyword-based fallback when LLM is unavailable."""
    msg = message.lower()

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
