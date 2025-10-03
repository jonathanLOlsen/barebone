# llm_adapter_ollama.py
# Minimal wrapper around Ollama's Python client.
# Exposes: ask_model(messages, expect_json=True) -> dict | str

from __future__ import annotations
from typing import List, Dict, Any, Union
import json

import ollama  # pip install ollama

MODEL_NAME = "llama3.2:3b"


def _normalize_messages(messages: Union[str, List[Dict[str, str]]]) -> List[Dict[str, str]]:
    """
    Accepts either:
      - a single user prompt (str)
      - a list of {role, content} dicts
    Ensures Ollama-compatible format.
    """
    if isinstance(messages, str):
        return [{"role": "user", "content": messages}]
    if isinstance(messages, list):
        # minimal validation
        out = []
        for m in messages:
            role = m.get("role", "user")
            content = m.get("content", "")
            out.append({"role": role, "content": content})
        return out
    raise TypeError("messages must be str or List[Dict[str,str]]")


def ask_model(messages: Union[str, List[Dict[str, str]]], expect_json: bool = True) -> Union[Dict[str, Any], str]:
    """
    Calls Ollama locally with the given messages.
    If expect_json=True, we request JSON mode and parse the response.
    Returns:
      - dict if expect_json and parsing succeeds
      - str otherwise
    """
    msgs = _normalize_messages(messages)

    kwargs: Dict[str, Any] = {
        "model": MODEL_NAME,
        "messages": msgs,
        # Keep streaming off to return a single response object
        "stream": False,
        # You can tune options here if needed, staying minimal for POC
        # "options": {"temperature": 0.2}
    }

    if expect_json:
        # Ollama's JSON mode: model will try to emit valid JSON
        kwargs["format"] = "json"

    resp = ollama.chat(**kwargs)
    content = resp.get("message", {}).get("content", "")

    if expect_json:
        # Be tolerant: trim fence markers/backticks if any
        txt = content.strip()
        if txt.startswith("```"):
            # Strip possible ```json ... ``` fences
            lines = [ln for ln in txt.splitlines() if not ln.strip().startswith("```")]
            txt = "\n".join(lines).strip()
        try:
            return json.loads(txt) if txt else {}
        except json.JSONDecodeError:
            # Fall back to raw text if JSON is malformed
            return {"_raw": content}
    else:
        return content


if __name__ == "__main__":
    # Tiny manual test: `python llm_adapter_ollama.py`
    demo = ask_model(
        [{"role": "system", "content": "You are a concise assistant."},
         {"role": "user", "content": "Return a JSON object with a key 'ok' set to true."}],
        expect_json=True,
    )
    print(demo)
