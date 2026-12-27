# Examples

Everything here is made up. There are no real keys, hosts, companies or people. Do not run it as a real service.

| Folder | What it holds |
| --- | --- |
| [`sample-agent`](sample-agent) | A small estate to find: one LangGraph agent, one n8n workflow and one Docker Compose file |
| [`reports`](reports) | What AgentRadar should say about that estate, as [Markdown](reports/sample-report.md), as [JSON](reports/sample-report.json) and as a [diagram](reports/sample-topology.mmd) |

**These reports were written by hand.** They show the goal. AgentRadar cannot scan yet, so `agentradar scan` does not produce them.

## How to read a finding

| Field | Meaning |
| --- | --- |
| `kind` | What was found: `framework`, `workflow`, `model`, `tool`, `secret_reference`, `trigger` or `output` |
| `name` | Its name |
| `path` | The file that shows it, starting from the scanned folder |
| `evidence` | The exact text in that file |
| `confidence` | How sure AgentRadar is, from 0 to 1 |
| `secret_names` | The names of secrets that it uses. Values are never shown. |

A test checks that every piece of evidence is really in the sample files, and that both reports list the same findings.
