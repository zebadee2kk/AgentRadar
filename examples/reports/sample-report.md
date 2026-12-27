# AgentRadar example report

> Made-up example, written by hand. AgentRadar cannot produce this report yet.

**Scanned:** `examples/sample-agent`

## Summary

Two automated AI workflows were found.

| Workflow | Runs | Sends its result to | Secrets it can use |
| --- | --- | --- | --- |
| LangGraph agent in `langgraph_agent.py` | Every hour, from Docker Compose | A webhook | OPENAI_API_KEY, SUMMARY_WEBHOOK_URL |
| n8n workflow "Example daily ticket digest" | Every day at 08:00, but it is switched off | Email | EXAMPLE_SMTP |

## Check these first

1. **The LangGraph agent runs without a person.** It starts every hour and sends text to an outside address. Check who owns it and where the webhook goes.
2. **The n8n workflow is off, but its email account is still connected.** Remove the workflow, or remove its access.

## Findings

| Kind | Name | File | Evidence | Confidence | Secret names |
| --- | --- | --- | --- | --- | --- |
| framework | langgraph | `langgraph_agent.py` | `from langgraph.graph import START, MessagesState, StateGraph` | 95% | none |
| model | gpt-4o-mini | `langgraph_agent.py` | `ChatOpenAI(model="gpt-4o-mini"` | 95% | OPENAI_API_KEY |
| tool | search_help_articles | `langgraph_agent.py` | `def search_help_articles(` | 90% | none |
| output | webhook | `langgraph_agent.py` | `requests.post(os.environ["SUMMARY_WEBHOOK_URL"]` | 80% | SUMMARY_WEBHOOK_URL |
| trigger | hourly loop | `docker-compose.yml` | `sleep 3600` | 60% | none |
| secret_reference | OPENAI_API_KEY | `docker-compose.yml` | `OPENAI_API_KEY: ${OPENAI_API_KEY}` | 95% | OPENAI_API_KEY |
| secret_reference | SUMMARY_WEBHOOK_URL | `.env.example` | `SUMMARY_WEBHOOK_URL` | 70% | SUMMARY_WEBHOOK_URL |
| workflow | Example daily ticket digest | `n8n_workflow.json` | `@n8n/n8n-nodes-langchain.agent` | 95% | none |
| trigger | daily at 08:00 | `n8n_workflow.json` | `0 8 * * *` | 90% | none |
| output | email | `n8n_workflow.json` | `n8n-nodes-base.emailSend` | 90% | EXAMPLE_SMTP |

Secret values are never shown, only their names. The [diagram](sample-topology.mmd) shows how the parts connect.
