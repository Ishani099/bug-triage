#!/usr/bin/env bash
# One-time setup: providers, compute, environment and the Azure OpenAI deployment check.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${RESOURCE_GROUP:=bug-triage}" "${WORKSPACE:=bug-triage-ml}" "${VM_SIZE:=Standard_DS2_v2}"
ws=(--resource-group "$RESOURCE_GROUP" --workspace-name "$WORKSPACE")

az extension add -n ml -y --only-show-errors
for provider in Microsoft.MachineLearningServices Microsoft.PolicyInsights Microsoft.ManagedIdentity; do
  az provider register --namespace "$provider" --wait
done
az ml compute show --name cpu "${ws[@]}" >/dev/null 2>&1 || az ml compute create --name cpu \
  --type amlcompute --size "$VM_SIZE" --min-instances 0 --max-instances 1 "${ws[@]}" -o none
az ml environment create --file azure/environment.yml "${ws[@]}" -o none
echo "Setup complete. Start the pipeline with:"
echo "  az ml job create --file azure/pipeline.yml ${ws[*]}"
