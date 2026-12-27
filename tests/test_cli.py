import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from agentradar.cli import main


def run(*args: str):
    return CliRunner().invoke(main, args)


def test_help_lists_every_command():
    result = run("--help")
    assert result.exit_code == 0
    for command in ("scan", "report", "diff"):
        assert command in result.stdout


def test_scan_prints_the_same_example_json_every_time():
    first, second = run("scan", "--path", "."), run("scan", "--path", ".")
    assert first.exit_code == 0
    assert first.stdout == second.stdout
    data = json.loads(first.stdout)
    assert data["example"] is True
    assert data["findings"][0]["name"] == "langgraph"


def test_scan_refuses_to_run_without_a_path():
    result = run("scan")
    assert result.exit_code != 0
    assert "--path" in result.stderr


def test_scan_does_not_read_the_folder(tmp_path: Path):
    (tmp_path / ".env").write_text("OPENAI_API_KEY=fake-value-for-test\n", encoding="utf-8")
    result = run("scan", "--path", str(tmp_path))
    assert result.exit_code == 0
    assert "fake-value-for-test" not in result.output
    assert result.stdout == run("scan", "--path", "does-not-exist").stdout


def test_report_prints_markdown():
    result = run("report", "--format", "markdown")
    assert result.exit_code == 0
    assert result.stdout.startswith("# AgentRadar example report")


def test_diff_prints_example_json():
    result = run("diff", "--previous", "old.json", "--current", "new.json")
    assert result.exit_code == 0
    assert set(json.loads(result.stdout)) == {"example", "added", "changed", "removed"}


@pytest.mark.parametrize(
    "args",
    [("scan", "--path", "."), ("report",), ("diff", "--previous", "a", "--current", "b")],
)
def test_every_command_says_that_its_output_is_an_example(args):
    assert "made-up example output" in run(*args).stderr
