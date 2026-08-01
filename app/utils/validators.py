"""Input validation helpers."""
from __future__ import annotations

VALID_CONFIG_PREFIXES = ("vless://", "vmess://", "trojan://", "reality://", "ss://")


def is_valid_config(text: str) -> bool:
    """Check whether a pasted string looks like a valid proxy config URI."""
    if not text:
        return False
    text = text.strip()
    if len(text) < 12 or len(text) > 4000:
        return False
    return text.lower().startswith(VALID_CONFIG_PREFIXES)


def escape_html(text: str) -> str:
    """Escape HTML special characters for safe display in HTML-mode messages."""
    if not text:
        return ""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
