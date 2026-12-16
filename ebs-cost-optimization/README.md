`tags = {
  Environment             = "dev"
  CostOptimizationExclude = "false"
  CleanupApproved         = "false"
}`                                                                                                                                                            `aws lambda invoke \
  --function-name dev-ebs-cost-optimization \
  --payload '{"action":"report"}' \
  --cli-binary-format raw-in-base64-out \
`                                                                            `aws logs tail \
  /aws/lambda/dev-ebs-cost-optimization \
  --follow   `                                                                        
`aws ec2 create-tags \
  --resources vol-0123456789 \
  --tags Key=CleanupApproved,Value=true   `                                                                          `aws lambda invoke \
  --function-name dev-ebs-cost-optimization \
  --payload '{"action":"cleanup"}' \
  --cli-binary-format raw-in-base64-out \
`                                            