# LINE bot with synthetic retrieval

This workflow receives text events from a trusted proxy, retrieves fictional
policy snippets by keyword, asks an OpenAI-compatible API for an answer, and
sends a LINE reply. Retrieval is lexical rather than vector-based.

```mermaid
flowchart LR
    LINE --> Proxy[Verify LINE signature]
    Proxy --> Webhook[Authenticated n8n webhook]
    Webhook --> Extract[Extract text events]
    Extract --> Retrieve[Retrieve synthetic context]
    Retrieve --> LLM[Generate answer]
    LLM --> Reply[Reply to LINE]
```

## Import and configure

1. In n8n, import `workflow.json` through **Workflows → Add workflow → Import
   from File**. Leave the workflow inactive during configuration.
2. Create and select a Header Auth credential in **Verified Proxy Webhook**.
   The proxy must authenticate its own requests with the matching header.
3. Replace the URL and model placeholder in **Generate Answer**, and select an
   HTTP Header Auth credential appropriate for the LLM endpoint.
4. Select an HTTP Header Auth credential containing the LINE channel access
   token in **Reply to LINE**. Store credentials in n8n, not in this export.
5. Deploy a separate trusted proxy that verifies `X-Line-Signature` against the
   raw request body using the LINE channel secret before forwarding events.
   Protect the proxy-to-n8n connection using the separate Header Auth secret;
   do not expose an unauthenticated route to the webhook. The proxy is not
   provided by this project.
6. Configure LINE to send webhooks to the proxy, activate the workflow, and
   send a synthetic text message. Change the webhook path if it conflicts with
   another workflow.

The proxy must preserve the JSON body, including `events` and `replyToken`.
The webhook acknowledges receipt immediately; non-text events and empty event
lists are ignored. The LLM response must use the OpenAI-compatible
`choices[0].message.content` shape.

## Limitations

The keyword corpus is embedded and synthetic. Unknown questions produce empty
context; the prompt asks the model to say it does not know, but cannot enforce
that result. No deduplication is implemented, so redelivered events can trigger
duplicate requests. LINE reply tokens expire and are single-use; slow or failed
LLM calls may prevent replies. External requests can fail without a fallback.
Use synthetic messages only and configure n8n execution-data retention.
