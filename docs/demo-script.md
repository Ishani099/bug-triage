# Demo script (5 minutes maximum)

Deploy first. Hide keys and subscription IDs.

| Time | Show |
|---|---|
| 0:00–0:30 | Architecture diagram and the problem |
| 0:30–1:20 | Pipeline graph, model version with tags, successful deploy workflow |
| 1:20–1:50 | `python3 scripts/gate-failure-demo.py` |
| 1:50–2:40 | `bash scripts/verify-endpoint.sh` (with key works, without fails) |
| 2:40–3:30 | `python3 -m app.triage events/report-sensitive.json` |
| 3:30–4:10 | Injection example: describe what actually happens |
| 4:10–4:40 | Dependency failure example |
| 4:40–5:00 | Rollback, from the decision note |
