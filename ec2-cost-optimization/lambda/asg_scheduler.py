
import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# AWS Auto Scaling client
asg_client = boto3.client("autoscaling")

def lambda_handler(event, context):

    action = event["action"]

    # Get all Auto Scaling Groups
    response = asg_client.describe_auto_scaling_groups()

    for asg in response["AutoScalingGroups"]:

        asg_name = asg["AutoScalingGroupName"]

        # Read ASG tags
        tags = {
            tag["Key"]: tag["Value"]
            for tag in asg.get("Tags", [])
        }

        # Process only development ASGs
        if tags.get("Environment") != "Development":
            continue

        logger.info("Processing ASG: %s", asg_name)

        if action == "stop":

            # Scale down development ASG
            asg_client.update_auto_scaling_group(
                AutoScalingGroupName=asg_name,
                MinSize=0,
                DesiredCapacity=0
            )

            logger.info("Scaled down ASG: %s", asg_name)

        elif action == "start":

            # Restore development ASG capacity
            min_size = int(tags["ScheduleMinSize"])
            desired_capacity = int(
                tags["ScheduleDesiredCapacity"]
            )

            asg_client.update_auto_scaling_group(
                AutoScalingGroupName=asg_name,
                MinSize=min_size,
                DesiredCapacity=desired_capacity
            )

            logger.info("Started ASG: %s", asg_name)

        else:
            raise ValueError("Invalid action")

    return {
        "status": "success",
        "action": action
    }
