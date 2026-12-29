# Cost and cleanup

The real-time endpoint bills for as long as it exists, even when idle. Delete it as soon as the evidence is captured. Run in the same account and Region as deployment, in this order.

```bash
stack=bug-triage
del() { aws cloudformation delete-stack --stack-name "$1" && aws cloudformation wait stack-delete-complete --stack-name "$1"; }

del "$stack"              # endpoint
del "$stack-guardrail"
del "$stack-studio"
del "$stack-pipeline"

# the model group must be empty first
for arn in $(aws sagemaker list-model-packages --model-package-group-name "$stack-registry" \
    --model-package-type Versioned --query 'ModelPackageSummaryList[].ModelPackageArn' --output text); do
  aws sagemaker delete-model-package --model-package-name "$arn"
done
del "$stack-registry"
del "$stack-github-iam"

bucket=$(aws cloudformation describe-stacks --stack-name "$stack-assets" \
  --query "Stacks[0].Outputs[?OutputKey=='ArtifactBucket'].OutputValue | [0]" --output text)
aws s3 rm "s3://$bucket" --recursive
del "$stack-assets"
```

If you attached the `app-iam.yaml` policy, detach it and delete its stack. Check that `aws sagemaker list-endpoints` is empty. If the Studio stack fails to delete, remove the leftover NFS security groups in its VPC and retry.
