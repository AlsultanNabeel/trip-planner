import json, os, urllib.request
from . import config


def call_llm(messages, tools):
    """Return the assistant message. Raises on any API problem."""
    body = {"model": config.MODEL, "messages": messages, "tools": tools, "tool_choice": "auto"}
    request = urllib.request.Request(
        config.BASE_URL.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + os.environ["LLM_API_KEY"]},
    )
    with urllib.request.urlopen(request, timeout=config.TIMEOUT_SECONDS) as response:
        return json.load(response)["choices"][0]["message"]
