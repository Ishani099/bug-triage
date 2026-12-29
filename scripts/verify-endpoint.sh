#!/usr/bin/env bash
# Show which approved model is live, then prove that only signed calls succeed.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${AWS_REGION:?Set AWS_REGION}"
export AWS_PAGER=""
endpoint="${WORKSHOP_STACK:-bug-triage}"

read -r status config < <(aws sagemaker describe-endpoint --endpoint-name "$endpoint" \
  --query '[EndpointStatus,EndpointConfigName]' --output text)
model=$(aws sagemaker describe-endpoint-config --endpoint-config-name "$config" \
  --query 'ProductionVariants[0].ModelName' --output text)
printf 'Endpoint %s: %s\n' "$endpoint" "$status"
aws sagemaker describe-model --model-name "$model" \
  --query 'PrimaryContainer.[Image,ModelDataUrl]' --output text

out=$(mktemp)
trap 'rm -f "$out"' EXIT
echo "--- Signed request (IAM SigV4)"
aws sagemaker-runtime invoke-endpoint --endpoint-name "$endpoint" \
  --content-type application/json --body fileb://events/report.json "$out" >/dev/null
cat "$out"; echo
echo "--- Unsigned request (expect HTTP 403)"
code=$(curl -sS -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' \
  --data-binary @events/report.json \
  "https://runtime.sagemaker.$AWS_REGION.amazonaws.com/endpoints/$endpoint/invocations")
echo "HTTP $code"
test "$code" = 403
