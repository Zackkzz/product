"""Minimal localhost Ollama chat client for prototype inference."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "qwen3.5:9b"


class OllamaError(Exception):
    """Raised when local inference does not return a usable chat response."""
 

def model_name():
    return os.environ.get("OLLAMA_MODEL", DEFAULT_MODEL)


def chat(messages, *, max_tokens=160, temperature=0.2, json_output=False):
    """Send one non-streaming chat request to the local Ollama service."""
    payload = {
        "model": model_name(),
        "messages": messages,
        "stream": False,
        "think": False,
        "options": {"temperature": temperature, "num_predict": max_tokens},
    }
    if json_output:
        payload["format"] = "json"
    body = json.dumps(payload).encode("utf-8")
    request = Request(OLLAMA_URL, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=120) as response:
            payload = json.load(response)
        if not isinstance(payload, dict) or not isinstance(payload.get("message"), dict):
            raise OllamaError("Ollama returned an invalid response")
        content = payload.get("message", {}).get("content", "")
        if not isinstance(content, str) or not content.strip():
            raise OllamaError("Ollama returned an empty response")
        return content.strip()
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
        raise OllamaError("Local Ollama inference failed") from error
