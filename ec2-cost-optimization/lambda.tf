
data "archive_file" "lambda_zip" {

  type = "zip"

  source_file = "${path.module}/lambda/asg_scheduler.py"

  output_path = "${path.module}/asg_scheduler.zip"
}

resource "aws_lambda_function" "asg_scheduler" {

  function_name = "dev-asg-scheduler"

  role = aws_iam_role.lambda_role.arn

  runtime = "python3.12"

  handler = "asg_scheduler.lambda_handler"

  filename = data.archive_file.lambda_zip.output_path

  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  timeout = 60

  memory_size = 128

  environment {
    variables = {
      AWS_REGION = "us-east-1"
    }
  }

  depends_on = [
    aws_iam_role_policy.lambda_policy
  ]
}
