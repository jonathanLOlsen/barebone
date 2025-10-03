# controller_core.py
# Controller that delegates the "should I use a tool?" decision to the LLM.

from typing import Any, Dict, List, Union
from llm_adapter_ollama import ask_model

def decide(user_text: str, tool_catalog: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Ask the LLM: should this be answered directly, or call one of the tools?
    Returns a dict like:
      {"action":"tool","name":"list_files","arguments":{"path":"."}}
    OR
      {"action":"final","answer":"..."}
    """
    tool_names = [t["name"] for t in tool_catalog]
    system_prompt = (
        "You are a controller. Decide how to handle the user query.\n"
        f"Available tools: {tool_names}\n"
        "Rules:\n"
        "- If the question is about files, call the 'list_files' tool.\n"
        "- Otherwise, answer directly.\n"
        "Respond in pure JSON with keys: action, and depending on action:\n"
        "  tool → {\"action\":\"tool\",\"name\":\"<tool>\",\"arguments\":{...}}\n"
        "  final → {\"action\":\"final\",\"answer\":\"...\"}\n"
    )

    decision = ask_model(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text},
        ],
        expect_json=True,
    )
    return decision


def finalize(tool_name: str, tool_result_json: Union[Dict, List, str]) -> Dict[str, str]:
    return {"action": "final", "answer": f"Result from {tool_name}: {tool_result_json}"}


if __name__ == "__main__":
    # test without MCP
    fake_catalog = [{"name": "list_files"}]
    print(decide("list the files here", fake_catalog))
    print(decide("hi there", fake_catalog))
