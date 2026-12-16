
# Stop development ASGs at 8 PM IST

resource "aws_cloudwatch_event_rule" "stop_rule" {

  name = "dev-asg-stop"

  schedule_expression = "cron(30 14 ? * MON-FRI *)"
}

resource "aws_cloudwatch_event_target" "stop_target" {

  rule = aws_cloudwatch_event_rule.stop_rule.name

  arn = aws_lambda_function.asg_scheduler.arn

  target_id = "StopASG"

  input = jsonencode({
    action = "stop"
  })
}

# Start development ASGs at 8 AM IST

resource "aws_cloudwatch_event_rule" "start_rule" {

  name = "dev-asg-start"

  schedule_expression = "cron(30 2 ? * MON-FRI *)"
}

resource "aws_cloudwatch_event_target" "start_target" {

  rule = aws_cloudwatch_event_rule.start_rule.name

  arn = aws_lambda_function.asg_scheduler.arn

  target_id = "StartASG"

  input = jsonencode({
    action = "start"
  })
}

# Allow EventBridge to invoke Lambda

resource "aws_lambda_permission" "allow_stop" {

  statement_id = "AllowStopEventBridge"

  action = "lambda:InvokeFunction"

  function_name = aws_lambda_function.asg_scheduler.function_name

  principal = "events.amazonaws.com"

  source_arn = aws_cloudwatch_event_rule.stop_rule.arn
}

resource "aws_lambda_permission" "allow_start" {

  statement_id = "AllowStartEventBridge"

  action = "lambda:InvokeFunction"

  function_name = aws_lambda_function.asg_scheduler.function_name

  principal = "events.amazonaws.com"

  source_arn = aws_cloudwatch_event_rule.start_rule.arn
}
