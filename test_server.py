from __future__ import annotations

import asyncio
import os
from unittest import mock

import pytest

from server_guard import (
    MAX_NAME_CHARS,
    SERVER_NAME,
    TOOL_NAMES,
    redact_secrets,
    sanitize_name,
    scrub_untrusted_text,
)

try:
    from mcp.server import MCPServer  # noqa: F401

    import server as mcp_server_mod

    _HAS_MCP_V2 = True
except ImportError:
    _HAS_MCP_V2 = False
    mcp_server_mod = None  # type: ignore[assignment]


def test_scrub_strips_bidi_and_tag_smuggling() -> None:
    smuggled = "Ada\u200b\u202eLovelace\U000e0041"
    assert scrub_untrusted_text(smuggled) == "AdaLovelace"


def test_sanitize_name_preserves_valid_and_falls_back_when_blank() -> None:
    assert sanitize_name("Ada") == "Ada"
    assert sanitize_name("   \u200b  ") == "World"


def test_sanitize_name_rejects_oversized_or_non_str_input() -> None:
    with pytest.raises(ValueError, match=str(MAX_NAME_CHARS)):
        sanitize_name("A" * (MAX_NAME_CHARS + 1))
    with pytest.raises(TypeError, match="string"):
        sanitize_name(123)  # type: ignore[arg-type]


def test_redact_secrets_masks_env_and_bearer_tokens() -> None:
    with mock.patch.dict(os.environ, {"MCP_API_KEY": "secret_mcp_token_123"}):
        masked = redact_secrets("Auth failed secret_mcp_token_123 Bearer abcdef1234567890")
        assert "secret_mcp_token_123" not in masked
        assert "abcdef1234567890" not in masked
        assert "***" in masked


def test_tool_registry_explicit_and_nonempty() -> None:
    assert TOOL_NAMES == ("hello_world", "server_health")
    assert SERVER_NAME == "QuickstartMCP"


@pytest.mark.skipif(not _HAS_MCP_V2, reason="local environment has the pre-v2 MCP SDK")
def test_hello_world() -> None:
    assert mcp_server_mod is not None
    assert mcp_server_mod.hello_world("Ada") == "Hello, Ada! This is running via MCP."
    assert mcp_server_mod.hello_world("Ada\u200b\U000e0041") == "Hello, Ada! This is running via MCP."


@pytest.mark.skipif(not _HAS_MCP_V2, reason="local environment has the pre-v2 MCP SDK")
def test_mcp_tool_registry_matches_allowlist_and_health() -> None:
    assert mcp_server_mod is not None
    registered = asyncio.run(mcp_server_mod.mcp.list_tools())
    names = tuple(tool.name for tool in registered)
    assert names == TOOL_NAMES
    health = mcp_server_mod.server_health()
    assert health["status"] == "ok"
    assert health["tools"] == list(TOOL_NAMES)
