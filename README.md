# MCP Quickstart (Python)

[![CI](https://github.com/turfin-logic/mcp-quickstart-python/actions/workflows/ci.yml/badge.svg)](https://github.com/turfin-logic/mcp-quickstart-python/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A minimal, hardened Model Context Protocol server built with the official Python
SDK. It uses the standard stdio transport, exposes typed tools (`hello_world`
and `server_health`) backed by an explicit `TOOL_NAMES` registry parity check,
and sanitizes/bounds inputs against Unicode smuggling before execution.

## Features

- Standard MCP stdio transport
- Typed `hello_world` and `server_health` tools
- Tool registry parity validation
- Unicode smuggling sanitization and input bounds
- Secrets redaction and stderr-only operational logging

## Quick start

1. Ensure Python 3.10+ is installed.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Run `python client.py`.

The client starts the server over stdio, performs the MCP handshake, lists the
available tools, and calls `hello_world`.

## Development checks

```bash
python -m pip install -r requirements-dev.txt
ruff check .
mypy .
pytest -q
```

The server writes protocol traffic to stdout through the SDK and binds logger
output strictly to stderr. Input validation, invisible Unicode stripping, and
secret redaction helpers live in `server_guard.py`.

## Scope

This repository is a local stdio quickstart. It is not a hosted MCP service,
and it does not execute arbitrary shell commands or persist user secrets.
