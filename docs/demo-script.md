# Demo script (5 minutes maximum)

Deploy everything before recording. Hide account IDs and never show credentials.

| Time | Show | Say |
|---|---|---|
| 0:00–0:30 | README diagram | The problem, and the two models' jobs. |
| 0:30–1:20 | SageMaker Studio pipeline graph; approved package in Model Registry; successful deploy workflow | Gate, manual approval, separate release. |
| 1:20–1:50 | `python scripts/gate-failure-demo.py` | A bad model is refused. |
| 1:50–2:40 | `bash scripts/verify-endpoint.sh` | Live model, signed call works, unsigned gets 403. |
| 2:40–3:30 | `python -m app.triage events/report-sensitive.json` | Secrets masked; validated summary. |
| 3:30–4:10 | `... events/report-injection.json` | What the safety layer did (describe what actually appears). |
| 4:10–4:40 | `BEDROCK_MODEL_ID=does-not-exist ...` | Routing survives; flagged for a human. |
| 4:40–5:00 | Decision note, rollback section | How to roll back and verify. |
