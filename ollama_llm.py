# ollama_llm.py
# Talk to a REAL model running on your own laptop with Ollama (free, offline).
#
# Setup once:   ollama pull llama3.2:3b
# Ollama must be running (it listens on http://localhost:11434).

import json
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"


def ollama_llm(system_prompt, user_message, model="llama3.2:3b"):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "stream": False,                                  # one full reply, not word by word
        "options": {"temperature": 0, "seed": 7},         # same input -> (nearly) same output
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        reply = json.loads(response.read())
    return reply["message"]["content"]
