"""A minimal, hardened MCP server using the official Python SDK."""
from __future__ import annotations

import logging
import sys
from typing import Any

from mcp.server import MCPServer

from server_guard import MAX_NAME_CHARS, SERVER_NAME, TOOL_NAMES, sanitize_name

# Reserve stdout strictly for MCP stdio JSON-RPC frames; log only to stderr.
_stderr_handler = logging.StreamHandler(sys.stderr)
_stderr_handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
logger = logging.getLogger(SERVER_NAME)
if not logger.handlers:
    logger.addHandler(_stderr_handler)
logger.setLevel(logging.INFO)
logger.propagate = False

mcp = MCPServer(SERVER_NAME)


@mcp.tool()
def hello_world(name: str = "World") -> str:
    """Return a greeting from the quickstart server."""
    safe_name = sanitize_name(name)
    return f"Hello, {safe_name}! This is running via MCP."


@mcp.tool()
def server_health() -> dict[str, Any]:
    """Report server status, registered tool registry, and input limits."""
    return {
        "server": SERVER_NAME,
        "status": "ok",
        "tools": list(TOOL_NAMES),
        "max_name_chars": MAX_NAME_CHARS,
    }


if __name__ == "__main__":
    # MCPServer uses stdio by default. stdout is reserved for protocol messages.
    mcp.run()
