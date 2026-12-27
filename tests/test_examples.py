"""The examples must stay true to each other, and safe to publish."""

import ast
import json
import re
from dataclasses import fields
from pathlib import Path

from agentradar.schemas import SCHEMA_VERSION, Finding, ScanResult

EXAMPLES = Path(__file__).parent.parent / "examples"
SAMPLE = EXAMPLES / "sample-agent"
REPORT = json.loads((EXAMPLES / "reports" / "sample-report.json").read_text(encoding="utf-8"))


def test_json_report_has_the_shape_of_a_scan_result():
    findings = []
    for item in REPORT["findings"]:
        assert set(item) == {field.name for field in fields(Finding)}
        assert 0 <= item["confidence"] <= 1
        findings.append(Finding(**{**item, "secret_names": tuple(item["secret_names"])}))
    rebuilt = ScanResult(findings=tuple(findings), example=True).to_dict()
    assert json.loads(json.dumps(rebuilt)) == REPORT
    assert REPORT["schema_version"] == SCHEMA_VERSION


def test_every_finding_is_really_in_the_sample_files():
    for item in REPORT["findings"]:
        text = (SAMPLE / item["path"]).read_text(encoding="utf-8")
        assert item["evidence"] in text, item
        for name in item["secret_names"]:
            assert name in text, item


def test_report_shows_each_kind_that_issue_55_asks_for():
    kinds = {item["kind"] for item in REPORT["findings"]}
    assert {"framework", "model", "tool", "secret_reference", "trigger", "output"} <= kinds


def test_markdown_report_lists_the_same_findings():
    text = (EXAMPLES / "reports" / "sample-report.md").read_text(encoding="utf-8")
    rows = [line for line in text.split("## Findings")[1].splitlines() if line.startswith("| ")][2:]
    assert len(rows) == len(REPORT["findings"])
    for row, item in zip(rows, REPORT["findings"], strict=True):
        assert row.startswith(f"| {item['kind']} | {item['name']} | `{item['path']}` | `{item['evidence']}` |")
        for name in item["secret_names"]:
            assert name in row


def test_diagram_names_every_secret_and_output():
    text = (EXAMPLES / "reports" / "sample-topology.mmd").read_text(encoding="utf-8")
    for item in REPORT["findings"]:
        if item["kind"] == "output":
            assert f"Output: {item['name']}" in text
        for name in item["secret_names"]:
            assert name in text


def test_sample_files_are_valid():
    ast.parse((SAMPLE / "langgraph_agent.py").read_text(encoding="utf-8"))
    workflow = json.loads((SAMPLE / "n8n_workflow.json").read_text(encoding="utf-8"))
    names = {node["name"] for node in workflow["nodes"]}
    for source, outputs in workflow["connections"].items():
        targets = {link["node"] for branch in outputs["main"] for link in branch}
        assert {source} | targets <= names


def test_examples_hold_only_placeholders():
    values = dict(
        line.split("=", 1)
        for line in (SAMPLE / ".env.example").read_text(encoding="utf-8").splitlines()
        if line and not line.startswith("#")
    )
    assert values == {
        "OPENAI_API_KEY": "replace-me",
        "SUMMARY_WEBHOOK_URL": "https://example.invalid/webhook",
    }
    for path in EXAMPLES.rglob("*"):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for host in re.findall(r"https?://([^/\s\"')]+)", text) + re.findall(r"@([\w-]+\.[\w.-]+)", text):
            assert host.endswith("example.invalid"), (path, host)
        assert not re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", text), path
