"""Pure-stdlib input validation, smuggling scrubbing, and secret redaction."""
from __future__ import annotations

import functools
import os
import re
import sys
import unicodedata

SERVER_NAME = "QuickstartMCP"

# Explicit tool allowlist so an unintended @mcp.tool() fails CI parity checks.
TOOL_NAMES: tuple[str, ...] = ("hello_world", "server_health")

MAX_NAME_CHARS = 120

_CONTROL_RANGES = ((0x00, 0x08), (0x0B, 0x1F), (0x7F, 0x9F))
_DEFAULT_IGNORABLE_RANGES = (
    (0x00AD, 0x00AD),
    (0x034F, 0x034F),
    (0x061C, 0x061C),
    (0x115F, 0x1160),
    (0x17B4, 0x17B5),
    (0x180B, 0x180F),
    (0x200B, 0x200F),
    (0x202A, 0x202E),
    (0x2060, 0x206F),
    (0x3164, 0x3164),
    (0xFE00, 0xFE0F),
    (0xFEFF, 0xFEFF),
    (0xFFA0, 0xFFA0),
    (0xFFF0, 0xFFF8),
    (0x1BCA0, 0x1BCA3),
    (0x1D173, 0x1D17A),
    (0xE0000, 0xE0FFF),
)
_SENSITIVE_SUFFIXES = ("_KEY", "_TOKEN", "_SECRET", "_PASSWORD", "_CREDENTIAL")
_TOKEN_PATTERNS = (
    re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{12,}", re.IGNORECASE),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}"),
)


@functools.lru_cache(maxsize=1)
def _scrub_table() -> dict[int, None]:
    table: dict[int, None] = {}
    for low, high in _CONTROL_RANGES + _DEFAULT_IGNORABLE_RANGES:
        for cp in range(low, high + 1):
            table[cp] = None
    for cp in range(sys.maxunicode + 1):
        if unicodedata.category(chr(cp)) == "Cf":
            table[cp] = None
    return table


def scrub_untrusted_text(text: str) -> str:
    """Remove invisible control, Cf format, and tag-smuggling code points."""
    if not text:
        return ""
    return text.translate(_scrub_table())


def sanitize_name(name: str = "World") -> str:
    """Validate and clean a greeting target within strict length bounds."""
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    cleaned = " ".join(scrub_untrusted_text(name).split())
    if len(cleaned) > MAX_NAME_CHARS:
        raise ValueError(f"name exceeds {MAX_NAME_CHARS} character limit")
    return cleaned or "World"


def redact_secrets(text: str) -> str:
    """Mask environment secrets (>=8 chars) and common bearer/API token patterns."""
    if not text:
        return ""
    out = text
    candidates = [
        val
        for key, val in os.environ.items()
        if val
        and len(val) >= 8
        and (
            key.upper().endswith(_SENSITIVE_SUFFIXES)
            or key.upper() in {"GH_TOKEN", "GITHUB_TOKEN"}
        )
    ]
    for secret in sorted(set(candidates), key=len, reverse=True):
        out = out.replace(secret, "***")
    for pattern in _TOKEN_PATTERNS:
        out = pattern.sub("***", out)
    return out
