# chat_cli.py
# Simple CLI chat loop with controller + MCP client + Ollama.

from controller_core import decide, finalize
from mcp_client import list_tools_once, call_tool_once
from llm_adapter_ollama import ask_model
import os

def main():
    here = os.path.dirname(__file__)
    server = os.path.join(here, "filelist.py")

    # load tool catalog
    tool_catalog = list_tools_once(server)

    print("Barebone Chat (type 'exit' to quit)")
    while True:
        user_text = input("> ").strip()
        if user_text.lower() in {"exit", "quit"}:
            break

        decision = decide(user_text, tool_catalog)

        if decision["action"] == "tool":
            result = call_tool_once(server, decision["name"], decision["arguments"])
            final = finalize(decision["name"], result)
            print(final["answer"])

        elif decision["action"] == "final":
            # for demo, pipe through LLM
            llm_resp = ask_model(user_text, expect_json=False)
            print(llm_resp if isinstance(llm_resp, str) else str(llm_resp))

if __name__ == "__main__":
    main()
