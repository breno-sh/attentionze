"""
core/llm.py — Handles streaming communication with Ollama API.
"""

import json
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"


def chat_generate(model_name: str, context_history: str, temperature: float = 0.2, num_ctx: int = 8192) -> str:
    """
    Send a prompt to the Ollama model and stream the response to stdout.
    Returns the full response string.
    """
    payload = {
        "model": model_name,
        "prompt": context_history,
        "stream": True,
        "options": {
            "temperature": temperature,
            "num_ctx": num_ctx,
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, stream=True, timeout=120)
        response.raise_for_status()

        full_response = ""
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                piece = chunk.get("response", "")
                full_response += piece
                print(piece, end="", flush=True)

        print()  # newline after stream ends
        return full_response

    except Exception as e:
        return f"[ERROR] LLM communication failed: {e}"
