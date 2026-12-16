
resource "aws_cloudwatch_event_rule" "ebs_schedule" {

  name = "dev-ebs-cleanup-daily"

  description = "Identify unattached development EBS volumes"

  schedule_expression = "cron(30 3 * * ? *)"
}

resource "aws_cloudwatch_event_target" "ebs_target" {

  rule = aws_cloudwatch_event_rule.ebs_schedule.name

  target_id = "EBSCleanupLambda"

  arn = aws_lambda_function.ebs_cleanup.arn

  input = jsonencode({
    action = "report"
  })
}

resource "aws_lambda_permission" "allow_eventbridge" {

  statement_id = "AllowEventBridgeInvoke"

  action = "lambda:InvokeFunction"

  function_name = aws_lambda_function.ebs_cleanup.function_name

  principal = "events.amazonaws.com"

  source_arn = aws_cloudwatch_event_rule.ebs_schedule.arn
}
