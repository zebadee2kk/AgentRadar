"""The agentradar command line. Every command is a placeholder for now."""

from __future__ import annotations

import json
from pathlib import Path

import click

from agentradar import __version__
from agentradar.schemas import Finding, ScanResult

_NOTICE = "Placeholder: this is made-up example output. No files were read."

EXAMPLE_SCAN = ScanResult(
    findings=(
        Finding(
            kind="framework",
            name="langgraph",
            path="example/agent.py",
            evidence="imports langgraph",
            confidence=0.9,
            secret_names=("OPENAI_API_KEY",),
        ),
    ),
    example=True,
)


@click.group()
@click.version_option(__version__)
def main() -> None:
    """Find the AI agents on systems you own or have written permission to scan.

    This is an early version. The commands only show example output.
    """


@main.command()
@click.option("--path", required=True, type=click.Path(path_type=Path), help="Folder to scan.")
def scan(path: Path) -> None:
    """Show what a scan result will look like, as JSON."""
    click.echo(_NOTICE, err=True)
    click.echo(json.dumps(EXAMPLE_SCAN.to_dict(), indent=2))


@main.command()
@click.option(
    "--format", "output_format", type=click.Choice(["markdown"]), default="markdown", show_default=True,
    help="Report format.",
)
def report(output_format: str) -> None:
    """Show what a report will look like."""
    click.echo(_NOTICE, err=True)
    click.echo("# AgentRadar example report\n")
    click.echo("| Kind | Name | Path | Evidence | Confidence | Secret names |")
    click.echo("| --- | --- | --- | --- | --- | --- |")
    for item in EXAMPLE_SCAN.to_dict()["findings"]:
        secrets = ", ".join(item["secret_names"]) or "none"
        click.echo(
            f"| {item['kind']} | {item['name']} | {item['path']} | {item['evidence']} "
            f"| {item['confidence']:.0%} | {secrets} |"
        )


@main.command()
@click.option("--previous", required=True, type=click.Path(path_type=Path), help="The older scan result.")
@click.option("--current", required=True, type=click.Path(path_type=Path), help="The newer scan result.")
def diff(previous: Path, current: Path) -> None:
    """Show what a comparison of two scans will look like, as JSON."""
    click.echo(_NOTICE, err=True)
    click.echo(json.dumps({"example": True, "added": ["langgraph"], "changed": [], "removed": []}, indent=2))
