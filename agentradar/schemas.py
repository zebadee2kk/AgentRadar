"""The shape of AgentRadar's results.

A first draft, only large enough for the placeholder commands. There is no
field for a secret's value, only for its name, and there must never be one.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from agentradar.redaction import redact_all

SCHEMA_VERSION = "0.1"


@dataclass(frozen=True)
class Finding:
    """One sign of an agent or workflow."""

    kind: str
    name: str
    path: str
    evidence: str
    confidence: float
    secret_names: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScanResult:
    """Everything one scan found."""

    findings: tuple[Finding, ...]
    example: bool = False

    def to_dict(self) -> dict[str, Any]:
        """The only form to print or save: every string has been redacted."""
        return {"schema_version": SCHEMA_VERSION, **redact_all(asdict(self))}
