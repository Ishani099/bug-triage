# Reused code and contributions

Base: [rav94/sagemaker-ai-signal-to-action-workshop](https://github.com/rav94/sagemaker-ai-signal-to-action-workshop) by Ravindu Fernando, MIT licence (see `LICENSE`), commit `5454c52`.

## Reused unchanged
- `.github/workflows/deploy-approved.yml`
- `.gitignore`
- `LICENSE`
- `bootstrap.yaml`
- `pipeline.yaml`
- `requirements.txt`

## Reused and adapted
Renamed to the bug triage domain; new features, gate with two criteria, unit-test job.
- `.dockerignore`
- `.github/workflows/ci.yml`
- `Dockerfile`
- `README.md`
- `github-deploy-iam.yaml`
- `registry.yaml`
- `scripts/deploy-approved.sh`
- `scripts/deploy.sh`
- `scripts/package-model.sh`
- `scripts/pipeline-definition.py`
- `scripts/setup-github-iam.sh`
- `scripts/smoke-containers.sh`
- `src/dataset.py`
- `src/evaluate.py`
- `src/serve.py`
- `src/train.py`
- `studio.yaml`
- `template.yaml`

## New
- `app/__init__.py`
- `app/redaction.py`
- `app/triage.py`
- `app/validation.py`
- `app-iam.yaml`
- `data/bug_reports.csv`
- `docs/architecture.dot`
- `docs/architecture.png`
- `docs/cleanup.md`
- `docs/decision-note.md`
- `docs/demo-script.md`
- `docs/evidence/README.md`
- `docs/proposal.md`
- `events/report-ambiguous.json`
- `events/report-injection.json`
- `events/report-invalid.json`
- `events/report-sensitive.json`
- `events/report.json`
- `guardrail.yaml`
- `requirements-app.txt`
- `requirements-dev.txt`
- `scripts/gate-failure-demo.py`
- `scripts/verify-endpoint.sh`
- `src/gate.py`
- `tests/conftest.py`
- `tests/test_gate.py`
- `tests/test_triage.py`

## Who did what
The new and adapted files were drafted with AI assistance (Claude).

My own work (complete before submitting): TODO - for example review, changes, AWS deployment, testing and evidence.
