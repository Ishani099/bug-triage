#!/usr/bin/env bash
# One-time: let the GitHub workflow on main sign in without any stored password.
set -euo pipefail
repo="${1:?Usage: bash scripts/setup-github.sh OWNER/REPO}"
: "${RESOURCE_GROUP:=bug-triage}" "${WORKSPACE:=bug-triage-ml}" "${IDENTITY_REGION:=koreacentral}"

subject=$(gh api "repos/$repo" \
  --jq '"repo:\(.owner.login)@\(.owner.id)/\(.name)@\(.id):ref:refs/heads/main"')
az identity create -g "$RESOURCE_GROUP" -n bug-triage-github -l "$IDENTITY_REGION" -o none
az identity federated-credential create -g "$RESOURCE_GROUP" --identity-name bug-triage-github \
  -n github-main --issuer https://token.actions.githubusercontent.com \
  --subject "$subject" --audiences api://AzureADTokenExchange -o none
principal=$(az identity show -g "$RESOURCE_GROUP" -n bug-triage-github --query principalId -o tsv)
scope=$(az resource show -g "$RESOURCE_GROUP" -n "$WORKSPACE" \
  --resource-type Microsoft.MachineLearningServices/workspaces --query id -o tsv)
az role assignment create --assignee-object-id "$principal" --assignee-principal-type ServicePrincipal \
  --role "AzureML Data Scientist" --scope "$scope" -o none

echo "Add these as GitHub repository VARIABLES:"
echo "AZURE_CLIENT_ID=$(az identity show -g "$RESOURCE_GROUP" -n bug-triage-github --query clientId -o tsv)"
echo "AZURE_TENANT_ID=$(az account show --query tenantId -o tsv)"
echo "AZURE_SUBSCRIPTION_ID=$(az account show --query id -o tsv)"
