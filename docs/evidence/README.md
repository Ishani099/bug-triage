# Evidence checklist

Save screenshots here with these names. Tick each one once captured.

| Done | File | Shows | Rubric |
|---|---|---|---|
| [ ] | 01-pipeline.png | Successful pipeline execution graph | Automated pipeline |
| [ ] | 02-evaluation.png | evaluation.json and passed condition | Gate |
| [ ] | 03-gate-fail.png | Local rejection output (and optional cloud Fail step) | Failure test |
| [ ] | 04-registry.png | Versions, metrics, PendingManualApproval then Approved | Registry and approval |
| [ ] | 05-deploy.png | GitHub Actions run with the package ARN | CI/CD |
| [ ] | 06-verify.png | verify-endpoint.sh output, including HTTP 403 | Authenticated inference |
| [ ] | 07-fm.png | Successful triage output | FM integration, validation |
| [ ] | 08-pii.png | Sensitive example with masked values | PII |
| [ ] | 09-guardrail.png | Injection example and guardrail configuration | Safety |
| [ ] | 10-failure.png | Dependency failure output | Failure handling |
| [ ] | 11-tests.png | pytest result | Validation, safety |
| [ ] | 12-cleanup.png | Deleted stacks | Cost hygiene |
