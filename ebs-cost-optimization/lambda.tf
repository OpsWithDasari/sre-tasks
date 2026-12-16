
data "archive_file" "lambda_zip" {

  type = "zip"

  source_file = "${path.module}/lambda/ebs_cleanup.py"

  output_path = "${path.module}/ebs_cleanup.zip"
}

resource "aws_cloudwatch_log_group" "lambda_logs" {

  name = "/aws/lambda/dev-ebs-cleanup"

  retention_in_days = 30
}

resource "aws_lambda_function" "ebs_cleanup" {

  function_name = "dev-ebs-cost-optimization"

  role = aws_iam_role.lambda_role.arn

  runtime = "python3.12"

  handler = "ebs_cleanup.lambda_handler"

  filename = data.archive_file.lambda_zip.output_path

  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  timeout = 120

  memory_size = 256

  depends_on = [
    aws_iam_role_policy.lambda_policy,
    aws_cloudwatch_log_group.lambda_logs
  ]
}
