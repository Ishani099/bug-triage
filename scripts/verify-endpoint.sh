#!/usr/bin/env bash
# Show the live model, then prove that only authenticated calls succeed.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${RESOURCE_GROUP:=bug-triage}" "${WORKSPACE:=bug-triage-ml}" "${ENDPOINT:=bug-triage-ishani099}"
ws=(--resource-group "$RESOURCE_GROUP" --workspace-name "$WORKSPACE")

az ml online-deployment show --name blue --endpoint-name "$ENDPOINT" "${ws[@]}" \
  --query '{model:model, instance:instance_type, state:provisioning_state}' -o table
url=$(az ml online-endpoint show --name "$ENDPOINT" "${ws[@]}" --query scoring_uri -o tsv)
key=$(az ml online-endpoint get-credentials --name "$ENDPOINT" "${ws[@]}" --query primaryKey -o tsv)

echo "--- With key"
curl -sS -H "Authorization: Bearer $key" -H 'Content-Type: application/json' \
  --data-binary @events/report.json "$url"; echo
echo "--- Without key (expect 401 or 403)"
code=$(curl -sS -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' \
  --data-binary @events/report.json "$url")
echo "HTTP $code"
[[ "$code" == 401 || "$code" == 403 ]]
