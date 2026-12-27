# AgentRadar

**AgentRadar finds the AI agents and automated AI workflows on systems you own, and shows what each one can reach.**

> **Status: planning (pre-MVP).** The commands install and run, but they only print made-up example output. Nothing here is ready for production use.

## Use it only where you are authorised

- **Scan only systems you own or have written permission to scan.** AgentRadar is for defence: finding, listing and managing the risk of AI agents.
- **AgentRadar must never output a secret value.** Reports may name a secret, such as `OPENAI_API_KEY`, but never show what it contains.
- Do not put real secrets, private hostnames or client names in issues, examples or reports in this public repository.

## Why

AI agents are easy to create and easy to forget. They can run on a schedule, hold API keys and change other systems without anyone keeping a list. Most agent tools watch agents you already know about. AgentRadar is meant to find the ones you do not.

## What it will do

1. Scan the folders you choose for signs of AI agents and workflows.
2. Report the likely framework, model, tools and secret names, with the evidence and a confidence level.
3. Give each agent a fingerprint ("Agent DNA") and show what changed between scans.
4. Write reports for people (Markdown) and for tools (JSON), with diagrams.

```mermaid
flowchart LR
    A[Folders you choose] --> B[Scanner]
    B --> C[Detectors and redaction]
    C --> D[Findings]
    D --> E[Reports and diagrams]
    D --> F[Agent DNA]
    F --> G[Changes between scans]
```

## Try the commands

You need Python 3.11 or later. The commands show the intended design with example output. They do not read your files yet.

```bash
pip install -e .
agentradar --help
agentradar scan --path .
agentradar report --format markdown
agentradar diff --previous old.json --current new.json
```

To see what a real report should look like, read the [example report](examples/reports/sample-report.md).

To run the tests: `pip install -e ".[dev]"`, then `pytest`.

## Where to start

Read the [build order](docs/project/build-order.md). It says which issues to do first.

| Topic | Issues |
| --- | --- |
| Finding agents | [#1](https://github.com/zebadee2kk/AgentRadar/issues/1), [#10](https://github.com/zebadee2kk/AgentRadar/issues/10) |
| Handling secrets safely | [#11](https://github.com/zebadee2kk/AgentRadar/issues/11) |
| Agent DNA and changes | [#2](https://github.com/zebadee2kk/AgentRadar/issues/2) |
| Inventory | [#3](https://github.com/zebadee2kk/AgentRadar/issues/3) |
| Diagrams | [#4](https://github.com/zebadee2kk/AgentRadar/issues/4) |
| Risk score | [#5](https://github.com/zebadee2kk/AgentRadar/issues/5) |
| Scheduled scans | [#6](https://github.com/zebadee2kk/AgentRadar/issues/6) |
| Network discovery | [#7](https://github.com/zebadee2kk/AgentRadar/issues/7) |
| Responsible use | [#22](https://github.com/zebadee2kk/AgentRadar/issues/22) |
| Threat model | [#50](https://github.com/zebadee2kk/AgentRadar/issues/50) |

To make a first contribution, pick an open issue from the earliest unfinished step in the build order, say on the issue that you are working on it, and open a small pull request that links to it. The project has no licence yet ([#62](https://github.com/zebadee2kk/AgentRadar/issues/62)), so please ask there before you reuse the code or send a large change.

## Launch checklist

- [ ] Documentation foundation ([#53](https://github.com/zebadee2kk/AgentRadar/issues/53))
- [ ] Responsible-use and data-handling rules ([#22](https://github.com/zebadee2kk/AgentRadar/issues/22), [#43](https://github.com/zebadee2kk/AgentRadar/issues/43))
- [ ] Licence chosen ([#62](https://github.com/zebadee2kk/AgentRadar/issues/62))
- [ ] Installable command-line tool ([#54](https://github.com/zebadee2kk/AgentRadar/issues/54))
- [ ] Tests that prove secret values never appear in output ([#11](https://github.com/zebadee2kk/AgentRadar/issues/11), [#45](https://github.com/zebadee2kk/AgentRadar/issues/45))
- [ ] Filesystem scanner with at least five indicators ([#1](https://github.com/zebadee2kk/AgentRadar/issues/1), [#10](https://github.com/zebadee2kk/AgentRadar/issues/10))
- [ ] Markdown and JSON reports ([#1](https://github.com/zebadee2kk/AgentRadar/issues/1))
- [ ] Tests run on every pull request ([#13](https://github.com/zebadee2kk/AgentRadar/issues/13))
- [ ] Demo report made from fake data ([#21](https://github.com/zebadee2kk/AgentRadar/issues/21))
- [ ] Positioning checked against similar tools ([#15](https://github.com/zebadee2kk/AgentRadar/issues/15))
