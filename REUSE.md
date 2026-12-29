# Reused code and contributions

Base: [rav94/sagemaker-ai-signal-to-action-workshop](https://github.com/rav94/sagemaker-ai-signal-to-action-workshop) by Ravindu Fernando, MIT licence (see `LICENSE`), commit `5454c52`. The workshop targets AWS; the Azure pipeline, deployment and clients here are new.

## Reused unchanged
- `.gitignore`
- `LICENSE`

## Reused and adapted
- `.github/workflows/ci.yml`
- `.github/workflows/deploy-approved.yml`
- `README.md`
- `requirements.txt`
- `src/dataset.py`
- `src/evaluate.py`
- `src/serve.py`
- `src/train.py`

## New
- `app/__init__.py`
- `app/azure_ai.py`
- `app/redaction.py`
- `app/triage.py`
- `app/validation.py`
- `azure/code/score.py`
- `azure/conda.yml`
- `azure/deployment.yml`
- `azure/endpoint.yml`
- `azure/environment.yml`
- `azure/pipeline.yml`
- `data/bug_reports.csv`
- `docs/architecture.dot`
- `docs/architecture.png`
- `docs/cleanup.md`
- `docs/decision-note.md`
- `docs/demo-script.md`
- `docs/evidence/README.md`
- `events/report-ambiguous.json`
- `events/report-injection.json`
- `events/report-invalid.json`
- `events/report-sensitive.json`
- `events/report.json`
- `requirements-dev.txt`
- `scripts/deploy-model.sh`
- `scripts/gate-failure-demo.py`
- `scripts/setup-azure.sh`
- `scripts/setup-github.sh`
- `scripts/verify-endpoint.sh`
- `src/gate.py`
- `src/register.py`
- `tests/conftest.py`
- `tests/test_gate.py`
- `tests/test_triage.py`

## Who did what
The new and adapted files were drafted with AI assistance (Claude).

My own work (complete before submitting): TODO.
