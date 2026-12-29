# n8n Workflow Templates

Three inactive n8n templates demonstrate automation with fictional insurance data.
They show how to retrieve policy context for a LINE bot, flag upcoming policy
expirations, and produce a daily summary without exposing customer information.

```mermaid
flowchart LR
    LINE[LINE event] --> Proxy[Signature-verifying proxy]
    Proxy --> RAG[Keyword retrieval and LLM]
    RAG --> Reply[LINE reply]
    Schedule[Daily schedule] --> Data[Synthetic policies]
    Data --> Alerts[Expiry alerts]
    Data --> Report[Daily report]
    Alerts --> Receiver[Notification endpoint]
    Report --> Receiver
```

## Start in five minutes

Prerequisites: Docker, an n8n instance, and a web browser. For local checks,
install Python 3 and Node.js. The commands below use PowerShell.

```powershell
Copy-Item .env.example .env
docker volume create n8n_data
docker run --rm -it --name n8n -p 5678:5678 --env-file .env -v n8n_data:/home/node/.n8n n8nio/n8n
```

Open `http://localhost:5678`, complete the initial n8n setup, and import a
workflow through **Workflows → Add workflow → Import from File**. See its
README for setup and testing:

- [LINE bot with retrieval](workflows/line-rag/README.md)
- [Policy expiry alerts](workflows/policy-expiry/README.md)
- [Daily policy report](workflows/daily-report/README.md)

All workflows are inactive on import. The HTTP endpoints and credential IDs are
placeholders: replace them and select locally configured credentials before
running their HTTP nodes. The LINE flow additionally requires a separate
signature-verifying proxy. No proxy or external services are included.

## Local checks

```powershell
python -m unittest discover -s tests -p test_workflows.py
python -m tabnanny tests\test_workflows.py
python -m json.tool workflows\line-rag\workflow.json > $null
python -m json.tool workflows\policy-expiry\workflow.json > $null
python -m json.tool workflows\daily-report\workflow.json > $null
```

The tests execute the JavaScript in the relevant Code nodes with synthetic
inputs. These checks do not execute n8n or external integrations.

## Design decisions and trade-offs

- Embedded synthetic records make the examples self-contained, but are not a
  persistent policy database.
- Keyword matching makes retrieval understandable, but is not semantic search.
- Generic HTTP nodes avoid coupling to one notification provider, but require
  an endpoint and matching credentials.
- Schedules use `Asia/Bangkok`; expiry calculations use UTC calendar dates.
  The inclusive window is today through 30 days ahead.

## Limitations

These are demonstrations, not production deployments. There is no delivery
deduplication, retry orchestration, monitoring, persistent policy store, or
guarantee that model output is grounded. A slow LLM can cause a LINE reply
token to expire. n8n execution history may contain message data or reply tokens;
use synthetic messages only and configure retention before live testing.
Templates have not been verified against a specific n8n version.

All records and policy statements are fictional. Never export real credentials,
customer data, or execution data into this repository.
