# mcp_client.py
# Minimal client helpers for MCP (stdio transport).
# Exposes:
#   list_tools_once(server_path) -> list of tool specs
#   call_tool_once(server_path, name, arguments) -> tool result (dict/list/str)

import asyncio
import sys
from contextlib import AsyncExitStack
from typing import Any, Dict, List

from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession


def _server_params(server_path: str) -> StdioServerParameters:
    # Launch the MCP server: python <server_path>
    return StdioServerParameters(command=sys.executable, args=[server_path])


async def _list_tools(server_path: str) -> List[Dict[str, Any]]:
    async with AsyncExitStack() as stack:
        read, write = await stack.enter_async_context(stdio_client(_server_params(server_path)))
        session = ClientSession(read, write)
        await stack.enter_async_context(session)
        await session.initialize()
        result = await session.list_tools()
        return [t.model_dump() for t in result.tools]


async def _call_tool(server_path: str, name: str, arguments: Dict[str, Any]) -> Any:
    async with AsyncExitStack() as stack:
        read, write = await stack.enter_async_context(stdio_client(_server_params(server_path)))
        session = ClientSession(read, write)
        await stack.enter_async_context(session)
        await session.initialize()
        result = await session.call_tool(name, arguments)

        outputs = []
        for item in result.content:
            # Handle common MCP content types
            if getattr(item, "type", None) == "text":
                outputs.append(item.text)
            elif getattr(item, "type", None) == "json":
                outputs.append(item.data)
        if len(outputs) == 0:
            return None
        if len(outputs) == 1:
            return outputs[0]
        return outputs


def list_tools_once(server_path: str) -> List[Dict[str, Any]]:
    return asyncio.run(_list_tools(server_path))


def call_tool_once(server_path: str, name: str, arguments: Dict[str, Any]) -> Any:
    return asyncio.run(_call_tool(server_path, name, arguments))


if __name__ == "__main__":
    import os
    from pprint import pprint

    here = os.path.dirname(__file__)
    server = os.path.join(here, "filelist.py")

    print("Listing tools:")
    pprint(list_tools_once(server))

    print("\nCalling tool list_files:")
    pprint(call_tool_once(server, "list_files", {"path": "."}))
