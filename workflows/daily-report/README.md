# Synthetic daily policy report

This workflow summarizes fictional policies and posts a daily report with the
total and the number expiring today or within the next 30 days, inclusive.

```mermaid
flowchart LR
    Schedule[17:00 Bangkok] --> Source[Synthetic policies]
    Source --> Report[Build daily report]
    Report --> Send[POST report]
```

## Import and configure

1. In n8n, import `workflow.json` through **Workflows → Add workflow → Import
   from File**. Leave the workflow inactive during configuration.
2. Replace the `.invalid` URL in **Send Report** with your test notification
   endpoint and select an appropriate HTTP Header Auth credential.
3. Run the workflow manually to inspect the synthetic report, then activate it
   if scheduled delivery is desired. The example reports two total policies,
   one expiring within 30 days.

The schedule uses `Asia/Bangkok`; report and expiry dates use UTC calendar
dates. The endpoint receives `date`, `totalPolicies`, and
`expiringWithin30Days`. Invalid dates fail the execution. The placeholder
endpoint fails by design.

## Limitations

Records are generated each run, not read from a database. Reports can be sent
more than once after manual runs or retries. The template does not include
monitoring, delivery guarantees, or retries.
