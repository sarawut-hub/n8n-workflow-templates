# Synthetic policy expiry alerts

This workflow checks fictional policy dates every day and posts an alert for
each policy expiring today or within the next 30 days, inclusive.

```mermaid
flowchart LR
    Schedule[09:00 Bangkok] --> Source[Synthetic policies]
    Source --> Filter[Filter 0–30 days]
    Filter --> Alert[POST alert]
```

## Import and configure

1. In n8n, import `workflow.json` through **Workflows → Add workflow → Import
   from File**. Leave the workflow inactive during configuration.
2. Replace the `.invalid` URL in **Send Alert** with your test notification
   endpoint and select an appropriate HTTP Header Auth credential.
3. Run the workflow manually to inspect synthetic data, then activate it if
   scheduled delivery is desired. The example creates one policy seven days
   away and one 45 days away, so one alert is sent per execution.

The schedule uses `Asia/Bangkok`; date calculations use UTC calendar dates.
The endpoint receives `type`, `policyId`, `expiryDate`, and `daysRemaining`.
Invalid dates fail the execution. The placeholder endpoint fails by design.

## Limitations

Records are generated each run, not read from a database. Alerts are not
deduplicated and can recur on manual runs, retries, or subsequent days.
The template does not include monitoring, delivery guarantees, or retries.
