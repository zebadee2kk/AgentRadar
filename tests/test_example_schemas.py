"""The examples in docs/specs/example-schemas.md must be correct and agree with the code."""

import hashlib
import json
import re
from dataclasses import fields
from pathlib import Path

from agentradar.redaction import redact_all
from agentradar.schemas import Finding, ScanResult

TEXT = (Path(__file__).parent.parent / "docs" / "specs" / "example-schemas.md").read_text(encoding="utf-8")


def example(heading: str) -> dict:
    section = TEXT.split(f"\n## {heading}\n")[1].split("\n## ")[0]
    return json.loads(re.search(r"```json\n(.*?)```", section, re.DOTALL)[1])


def fingerprint(dna: dict) -> str:
    text = json.dumps(dna, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()


def test_finding_matches_the_code():
    scan = example("Finding")
    for item in scan["findings"]:
        assert set(item) == {field.name for field in fields(Finding)}
    findings = tuple(Finding(**{**item, "secret_names": tuple(item["secret_names"])}) for item in scan["findings"])
    assert json.loads(json.dumps(ScanResult(findings, example=True).to_dict())) == scan


def test_agent_uses_the_dna_and_fingerprint_shown():
    agent = example("Agent")
    assert agent["dna"] == example("Agent DNA")
    assert agent["fingerprint"] == fingerprint(agent["dna"])
    assert f"```text\n{agent['fingerprint']}\n```" in TEXT


def test_drift_event_explains_the_whole_change_of_fingerprint():
    agent, drift = example("Agent"), example("Drift event")
    assert drift["agent_id"] == agent["id"]
    assert drift["fingerprint_before"] == agent["fingerprint"]
    after = dict(agent["dna"])
    for change in drift["changes"]:
        assert f"| `{change['type']}` |" in TEXT
        assert after[change["field"]] == change["before"]
        after[change["field"]] = change["after"]
    assert drift["fingerprint_after"] == fingerprint(after)


def test_examples_hold_nothing_to_redact():
    for heading in ("Finding", "Agent DNA", "Agent", "Drift event"):
        assert redact_all(example(heading)) == example(heading)


def test_unbuilt_parts_are_marked_as_proposals():
    for heading in ("Agent DNA", "Agent", "Drift event"):
        row = next(line for line in TEXT.splitlines() if line.startswith(f"| [{heading}]("))
        assert "**Proposal.** Not built." in row
