# Example schemas

What AgentRadar's data should look like. Every value here is made up, and matches the [sample estate](../../examples/README.md).

| Example | State |
| --- | --- |
| [Finding](#finding) | **In the code**, as a first draft in `agentradar/schemas.py`. Only placeholder commands use it. |
| [Agent DNA](#agent-dna) | **Proposal.** Not built. Planned in step 7 of the [build order](../project/build-order.md). |
| [Agent](#agent) | **Proposal.** Not built. |
| [Drift event](#drift-event) | **Proposal.** Not built. Planned in step 8. |

The proposals can change when they are built. The fields for Agent DNA and drift come from [#2](https://github.com/zebadee2kk/AgentRadar/issues/2).

## Rules for all of them

- Show the names of secrets, never their values. See [SECURITY_MODEL.md](../../SECURITY_MODEL.md).
- Write `null`, or an empty list, when something is not known. Do not guess.
- Sort lists of names, so that the same agent always gives the same result.

## Finding

One sign of an agent or workflow, in one file. One agent usually has several findings.

```json
{
  "schema_version": "0.1",
  "findings": [
    {
      "kind": "model",
      "name": "gpt-4o-mini",
      "path": "langgraph_agent.py",
      "evidence": "ChatOpenAI(model=\"gpt-4o-mini\"",
      "confidence": 0.95,
      "secret_names": [
        "OPENAI_API_KEY"
      ]
    }
  ],
  "example": true
}
```

`example` is `true` when the data is made up.

## Agent DNA

What makes this agent what it is: its code, models, tools, access and triggers. It holds no dates or confidence, because those change when the agent does not.

```json
{
  "name": "langgraph_agent",
  "host": "example-host",
  "path": "langgraph_agent.py",
  "entrypoint": "python langgraph_agent.py",
  "frameworks": [
    "langgraph"
  ],
  "models": [
    {
      "provider": "openai",
      "name": "gpt-4o-mini"
    }
  ],
  "tools": [
    "search_help_articles"
  ],
  "secret_names": [
    "OPENAI_API_KEY",
    "SUMMARY_WEBHOOK_URL"
  ],
  "network_destinations": [],
  "prompt_hashes": [],
  "triggers": [
    "hourly loop"
  ],
  "runtime_user": null
}
```

Prompts can hold private text, so only their SHA-256 hashes are kept, in `prompt_hashes`.

**Fingerprint:** the SHA-256 hash of the DNA, written as JSON in UTF-8 with sorted keys and no spaces. The DNA above always gives:

```text
sha256:f364f675970e7bd56b8e1931f785beb12f907dac91c376f333a481852d846491
```

## Agent

One agent in the inventory. Its DNA describes it, and its fingerprint shows whether it has changed.

```json
{
  "id": "agent-0001",
  "status": "confirmed",
  "first_seen": "2026-01-01T08:00:00Z",
  "last_seen": "2026-01-02T08:00:00Z",
  "fingerprint": "sha256:f364f675970e7bd56b8e1931f785beb12f907dac91c376f333a481852d846491",
  "dna": {
    "name": "langgraph_agent",
    "host": "example-host",
    "path": "langgraph_agent.py",
    "entrypoint": "python langgraph_agent.py",
    "frameworks": [
      "langgraph"
    ],
    "models": [
      {
        "provider": "openai",
        "name": "gpt-4o-mini"
      }
    ],
    "tools": [
      "search_help_articles"
    ],
    "secret_names": [
      "OPENAI_API_KEY",
      "SUMMARY_WEBHOOK_URL"
    ],
    "network_destinations": [],
    "prompt_hashes": [],
    "triggers": [
      "hourly loop"
    ],
    "runtime_user": null
  }
}
```

`status` is `confirmed`, `suspected`, `ignored` or `removed`.

## Drift event

What changed in one agent between two scans. Here, its model changed, and it gained a tool and access to a secret.

```json
{
  "id": "drift-0001",
  "agent_id": "agent-0001",
  "detected_at": "2026-01-03T08:00:00Z",
  "fingerprint_before": "sha256:f364f675970e7bd56b8e1931f785beb12f907dac91c376f333a481852d846491",
  "fingerprint_after": "sha256:8368a348bb94e4316d40c0b335c38ccc1b8ed39b70333198f4d4af6c66b055ce",
  "changes": [
    {
      "type": "model_changed",
      "field": "models",
      "before": [
        {
          "provider": "openai",
          "name": "gpt-4o-mini"
        }
      ],
      "after": [
        {
          "provider": "openai",
          "name": "gpt-4o"
        }
      ]
    },
    {
      "type": "tool_added",
      "field": "tools",
      "before": [
        "search_help_articles"
      ],
      "after": [
        "search_help_articles",
        "send_email"
      ]
    },
    {
      "type": "secret_reference_added",
      "field": "secret_names",
      "before": [
        "OPENAI_API_KEY",
        "SUMMARY_WEBHOOK_URL"
      ],
      "after": [
        "OPENAI_API_KEY",
        "SMTP_PASSWORD",
        "SUMMARY_WEBHOOK_URL"
      ]
    }
  ]
}
```

| Change type | Meaning |
| --- | --- |
| `agent_added` | A new agent was found |
| `agent_removed` | An agent is gone |
| `model_changed` | It uses another model |
| `prompt_changed` | A prompt has another hash |
| `tool_added` | It has a new tool or integration |
| `secret_reference_added` | It can use another secret |
| `runtime_user_changed` | It runs as another user, such as root |
| `network_destination_added` | It contacts a new address |

## Still to decide

- **Moving an agent.** Host and path are part of the DNA, as in #2, so an agent that moves gets a new fingerprint. It needs another way to be recognised as the same agent.
- **Things that are taken away.** #2 lists no change types for a removed tool or secret.
