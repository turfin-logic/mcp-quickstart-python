# MCP Quickstart (Python)

A minimal, hardened Model Context Protocol server built with the official Python
SDK. It uses the standard stdio transport, exposes typed tools (`hello_world`
and `server_health`) backed by an explicit `TOOL_NAMES` registry parity check,
and sanitizes/bounds inputs against Unicode smuggling before execution.

## Setup
1. Ensure Python 3.10+ is installed.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Run `python client.py`; it starts the server over stdio, performs the MCP
   handshake, lists the tools and calls `hello_world`.

The server writes protocol traffic to stdout through the SDK and binds logger
output strictly to stderr. Input validation, invisible Unicode stripping, and
secret redaction helpers live in `server_guard.py`. Run `python -m pip install
-r requirements-dev.txt` for lint (`ruff`), type (`mypy`), and `pytest` checks.
