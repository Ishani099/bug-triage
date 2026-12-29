# Bug report triage on Azure

Report → mask sensitive data → Azure ML picks the team → Azure OpenAI drafts the ticket → validate → human.

![Architecture](docs/architecture.png)

[Decision note](docs/decision-note.md) · [Demo script](docs/demo-script.md) · [Evidence](docs/evidence/README.md) · [Cleanup](docs/cleanup.md) · [Reuse and contributions](REUSE.md)

## Local checks (no cloud needed)

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
python scripts/gate-failure-demo.py   # exits with an error: the bad model is rejected
```

## Azure (run in Cloud Shell, Bash)

Needs a resource group `bug-triage`, an Azure ML workspace `bug-triage-ml`, and an Azure AI resource with a `gpt-4.1-mini` deployment named `gpt-41-mini`.

```bash
bash scripts/setup-azure.sh
az ml job create --file azure/pipeline.yml -g bug-triage -w bug-triage-ml
bash scripts/setup-github.sh OWNER/REPO      # needs `gh auth login` first
```

Add the three printed values as GitHub repository **variables**. When the pipeline succeeds, approve the model:

```bash
az ml model list -n bug-triage -g bug-triage -w bug-triage-ml -o table
az ml model update -n bug-triage -v 1 --set tags.approval=Approved -g bug-triage -w bug-triage-ml
```

GitHub → Actions → **Deploy approved model** → Run workflow, version `1`. Then:

```bash
bash scripts/verify-endpoint.sh
```

Optional cloud evidence for the gate (the pipeline must fail at `register`):

```bash
az ml job create --file azure/pipeline.yml --set inputs.min_macro_f1=0.99 -g bug-triage -w bug-triage-ml
```

## Run the application

```bash
G="-g bug-triage"; W="-w bug-triage-ml"; AI=<your Azure AI resource name>
export ML_URL=$(az ml online-endpoint show -n bug-triage-ishani099 $G $W --query scoring_uri -o tsv)
export ML_KEY=$(az ml online-endpoint get-credentials -n bug-triage-ishani099 $G $W --query primaryKey -o tsv)
export AI_ENDPOINT=https://$AI.cognitiveservices.azure.com
export AI_KEY=$(az cognitiveservices account keys list $G -n $AI --query key1 -o tsv)

python3 -m app.triage events/report.json
python3 -m app.triage events/report-sensitive.json
python3 -m app.triage events/report-injection.json
python3 -m app.triage events/report-ambiguous.json
AI_MODEL=does-not-exist python3 -m app.triage events/report.json   # dependency failure
```

If **every** report is withheld, check the log line. Prompt Shields may not be offered in your region; `export PROMPT_SHIELD=off` then relies on the content filter built into the model deployment. Record that in the decision note.
