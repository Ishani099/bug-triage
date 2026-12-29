#!/usr/bin/env bash
# Deploy one APPROVED model version and verify it. Rollback = run with the previous version.
set -euo pipefail
cd "$(dirname "$0")/.."
version="${1:?Usage: bash scripts/deploy-model.sh MODEL_VERSION}"
[[ "$version" =~ ^[1-9][0-9]*$ ]] || { echo "Version must be a number." >&2; exit 2; }
: "${RESOURCE_GROUP:=bug-triage}" "${WORKSPACE:=bug-triage-ml}" "${ENDPOINT:=bug-triage-ishani099}"
ws=(--resource-group "$RESOURCE_GROUP" --workspace-name "$WORKSPACE")

approval=$(az ml model show --name bug-triage --version "$version" "${ws[@]}" \
  --query tags.approval --output tsv)
if [[ "$approval" != Approved ]]; then
  echo "Deployment blocked: bug-triage:$version has approval='$approval'." >&2
  exit 3
fi

build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
mkdir "$build/code"
cp azure/endpoint.yml azure/deployment.yml "$build/"
cp azure/code/score.py src/serve.py "$build/code/"

if ! az ml online-endpoint show --name "$ENDPOINT" "${ws[@]}" >/dev/null 2>&1; then
  az ml online-endpoint create --file "$build/endpoint.yml" --name "$ENDPOINT" "${ws[@]}" -o none
fi
action=create
az ml online-deployment show --name blue --endpoint-name "$ENDPOINT" "${ws[@]}" >/dev/null 2>&1 && action=update
az ml online-deployment "$action" --file "$build/deployment.yml" "${ws[@]}" \
  --set endpoint_name="$ENDPOINT" model="azureml:bug-triage:$version" \
  environment_variables.MODEL_VERSION="bug-triage:$version" -o none
az ml online-endpoint update --name "$ENDPOINT" "${ws[@]}" --traffic blue=100 -o none

response=$(az ml online-endpoint invoke --name "$ENDPOINT" "${ws[@]}" \
  --request-file events/report.json --output json)
echo "$response"
grep -q "bug-triage:$version" <<<"$response" || { echo "Verification failed: wrong model version." >&2; exit 1; }
echo "Verified: $ENDPOINT serves bug-triage:$version"
