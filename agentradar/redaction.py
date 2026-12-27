"""Remove secret values from text before anything is shown or saved.

This is a safety net. A detector must still never put a secret's value in a
finding: a secret with no telling name and no known format cannot be recognised
here. See SECURITY_MODEL.md.
"""

from __future__ import annotations

import re
from typing import Any

REDACTED = "[REDACTED]"

_SECRET_WORD = (
    r"(?:api[_-]?key|access[_-]?key|private[_-]?key|(?<=[_-])key|secret|token|passw(?:or)?d|pwd|passphrase"
    r"|credentials?|connection[_-]?string|dsn|webhook)"
)
_ENDS_HERE = r"(?=\s*(?:[,;)\]}#]|$))"

# Text that only points to a secret, such as ${NAME}, is safe and useful. A
# reference with a default value in it, such as ${NAME:-value}, does not count.
_REFERENCE = (
    r"""(?:\$\{\{[^{}|\n]*\}\}|\$\{\w+\}|(?-i:\$[A-Z_][A-Z0-9_]*|%[A-Z_][A-Z0-9_]*%)"""
    r"""|os\.environ\[["']\w+["']\]|os\.(?:getenv|environ\.get)\(["']\w+["']\)|process\.env\.\w+)"""
)

# A name that holds a secret, a separator, then its value. If it is not clear
# where the value ends, everything up to the end of the line is removed.
_ASSIGNMENT = re.compile(
    rf"""(?P<name>(?:(?<![\w.-])(?=[\w.-]*{_SECRET_WORD})[\w.-]++\\?["']?\s*(?:=>|:=|[=:])\s*"""
    rf"""|(?<!\S)--(?=[\w-]*{_SECRET_WORD})[\w-]++[ \t]+))"""
    rf"""(?:(?P<reference>(?P<quote>["']?)(?:{_REFERENCE}|\[REDACTED\])(?P=quote){_ENDS_HERE})"""
    r"""|\"{3}.*?(?:\"{3}|\Z)|'{3}.*?(?:'{3}|\Z)"""
    rf"""|"(?:\\.|[^"\\\n])*"{_ENDS_HERE}|'(?:\\.|[^'\\\n])*'{_ENDS_HERE}|[^\n]+)""",
    re.IGNORECASE | re.MULTILINE | re.DOTALL,
)

_KNOWN_FORMATS = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.DOTALL),
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),  # OpenAI, Anthropic, OpenRouter
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})"),
    re.compile(r"\bglpat-[A-Za-z0-9_-]{16,}"),
    re.compile(r"\bhf_[A-Za-z0-9]{20,}"),
    re.compile(r"\bxox[a-z]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\bhttps://hooks\.slack\.com/services/\S+"),
    re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    re.compile(r"\bAIza[A-Za-z0-9_-]{30,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]*"),  # JWT
)
_AUTH_HEADER = re.compile(r"""(\bauthorization\\?["']?\s*[:=]\s*\\?["']?(?:(?:bearer|basic|token)\s+)?)[^\s"']+""", re.IGNORECASE)
_BEARER = re.compile(r"\b(bearer\s+)[A-Za-z0-9._~+/=-]{16,}", re.IGNORECASE)
_URL_LOGIN = re.compile(r"(://)[^\s/]+@")


def _hide_value(match: re.Match[str]) -> str:
    return match[0] if match["reference"] else match["name"] + REDACTED


def redact(text: str) -> str:
    """Return the text with every recognised secret value replaced."""
    for pattern in _KNOWN_FORMATS:
        text = pattern.sub(REDACTED, text)
    text = _AUTH_HEADER.sub(rf"\1{REDACTED}", text)
    text = _BEARER.sub(rf"\1{REDACTED}", text)
    text = _URL_LOGIN.sub(rf"\1{REDACTED}@", text)
    return _ASSIGNMENT.sub(_hide_value, text)


def redact_all(value: Any) -> Any:
    """Apply redact() to every string inside lists, tuples and dictionaries."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {redact_all(key): redact_all(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(redact_all(item) for item in value)
    return value
