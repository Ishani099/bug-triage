# Bug report triage on AWS

Report → mask sensitive data → SageMaker picks the team → Bedrock drafts the ticket → validate → human.

![Architecture](docs/architecture.png)

[Proposal](docs/proposal.md) · [Decision note](docs/decision-note.md) · [Demo script](docs/demo-script.md) · [Evidence](docs/evidence/README.md) · [Cleanup](docs/cleanup.md) · [Reuse and contributions](REUSE.md)

## Run locally (no AWS account needed)

Python 3.13:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -v                      # gate, PII, validation, failure tests
python scripts/gate-failure-demo.py      # exits 1: the bad model is rejected
bash scripts/package-model.sh local-v1   # train and package
```

## Deploy to AWS

Needs AWS CLI v2, Docker with buildx, and a sandbox account. Use a bash shell (WSL on Windows). This creates billable resources: see [cleanup](docs/cleanup.md).

```bash
export AWS_PROFILE=<profile> AWS_REGION=us-east-1 WORKSHOP_ACCOUNT_ID=<12-digit id>
bash scripts/deploy.sh v1        # builds images, creates and starts the pipeline
```

If a job fails with a quota error, raise the quota in Service Quotas or set `WORKSHOP_TRAINING_INSTANCE_TYPE` / `WORKSHOP_EVALUATION_INSTANCE_TYPE` and run again with a new version label.

**GitHub access (once).** Push this repository to GitHub, then:

```bash
subject=$(gh api repos/OWNER/REPO --jq '"repo:\(.owner.login)@\(.owner.id)/\(.name)@\(.id):ref:refs/heads/main"')
bash scripts/setup-github-iam.sh "$subject"
```

Add the printed outputs as repository **variables** (Settings → Secrets and variables → Actions): `AWS_DEPLOY_ROLE_ARN` (GitHubDeployRoleArn), `AWS_MODEL_EXECUTION_ROLE_ARN` (ModelExecutionRoleArn), `AWS_REGION` (WorkshopRegion), `WORKSHOP_ACCOUNT_ID`, `WORKSHOP_STACK`.

**Approve and deploy.** After the pipeline succeeds:

```bash
aws sagemaker list-model-packages --model-package-group-name bug-triage-registry
aws sagemaker update-model-package --model-package-arn <arn> --model-approval-status Approved
```

Then GitHub → Actions → *Deploy approved SageMaker release* → Run workflow with that ARN, rollback box unchecked.

```bash
bash scripts/verify-endpoint.sh  # live model, signed call succeeds, unsigned call gets 403
```

**Optional cloud gate failure** (run only for evidence; it costs one training job):

```bash
aws sagemaker start-pipeline-execution --pipeline-name bug-triage-pipeline \
  --pipeline-parameters Name=Minimum_macro_f1,Value=0.99
```

## Foundation model

```bash
aws cloudformation deploy --template-file guardrail.yaml --stack-name bug-triage-guardrail
aws cloudformation describe-stacks --stack-name bug-triage-guardrail --query 'Stacks[0].Outputs'
export BEDROCK_GUARDRAIL_ID=<id> BEDROCK_GUARDRAIL_VERSION=<number>

python -m app.triage events/report.json             # normal
python -m app.triage events/report-sensitive.json   # masked
python -m app.triage events/report-injection.json   # should be withheld
python -m app.triage events/report-ambiguous.json   # low confidence
BEDROCK_MODEL_ID=does-not-exist python -m app.triage events/report.json   # dependency failure
```

`app-iam.yaml` is an optional least-privilege policy to attach to the identity that runs the app.
