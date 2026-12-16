### 1. Configure EBS Volume Tags
`tags = {
  Environment             = "dev"
  CostOptimizationExclude = "false"
  CleanupApproved         = "false"
}`


### 2. Execute Lambda in Report-Only Mode
`aws lambda invoke \
  --function-name dev-ebs-cost-optimization \
  --payload '{"action":"report"}' \
  --cli-binary-format raw-in-base64-out \
  response.json`


### 3. Monitor Lambda Execution Logs
`aws logs tail \
  /aws/lambda/dev-ebs-cost-optimization \
  --follow`


### 4. Approve an EBS Volume for Cleanup
`aws ec2 create-tags \
  --resources vol-0123456789 \
  --tags Key=CleanupApproved,Value=true`


### 5. Execute Lambda in Cleanup Mode
`aws lambda invoke \
  --function-name dev-ebs-cost-optimization \
  --payload '{"action":"cleanup"}' \
  --cli-binary-format raw-in-base64-out \
  cleanup-response.json`