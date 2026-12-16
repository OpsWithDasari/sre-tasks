
import boto3
import logging
from datetime import datetime, timezone, timedelta

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ec2 = boto3.client("ec2")

# Configuration
ENVIRONMENT = "dev"
MINIMUM_AGE_DAYS = 7


def get_unattached_volumes():

    response = ec2.describe_volumes(
        Filters=[
            {
                "Name": "status",
                "Values": ["available"]
            },
            {
                "Name": "tag:Environment",
                "Values": [ENVIRONMENT]
            }
        ]
    )

    return response["Volumes"]


def lambda_handler(event, context):

    action = event.get("action", "report")

    volumes = get_unattached_volumes()

    logger.info("Found %s unattached volumes", len(volumes))

    results = []

    for volume in volumes:

        volume_id = volume["VolumeId"]
        size = volume["Size"]
        created_time = volume["CreateTime"]

        tags = {
            tag["Key"]: tag["Value"]
            for tag in volume.get("Tags", [])
        }

        # Protect explicitly excluded volumes
        if tags.get("CostOptimizationExclude") == "true":
            continue

        # Calculate volume age
        age = datetime.now(timezone.utc) - created_time

        if age < timedelta(days=MINIMUM_AGE_DAYS):
            continue

        result = {
            "VolumeId": volume_id,
            "SizeGB": size,
            "AgeDays": age.days,
            "VolumeType": volume["VolumeType"]
        }

        # Default operation: report only
        if action == "report":

            logger.info("Unused volume identified: %s", result)

            results.append(result)
            continue

        # Cleanup requires explicit approval
        if action == "cleanup":

            if tags.get("CleanupApproved") != "true":
                logger.info(
                    "Skipping volume without approval: %s",
                    volume_id
                )
                continue

            # Create snapshot before deleting volume
            snapshot = ec2.create_snapshot(
                VolumeId=volume_id,
                Description=f"Backup before cleanup of {volume_id}",
                TagSpecifications=[
                    {
                        "ResourceType": "snapshot",
                        "Tags": [
                            {"Key": "Environment", "Value": ENVIRONMENT},
                            {"Key": "SourceVolume", "Value": volume_id},
                            {"Key": "Purpose", "Value": "PreCleanupBackup"}
                        ]
                    }
                ]
            )

            snapshot_id = snapshot["SnapshotId"]

            logger.info(
                "Snapshot created: %s for volume %s",
                snapshot_id,
                volume_id
            )

            # Delete only after snapshot request succeeds
            ec2.delete_volume(VolumeId=volume_id)

            result["SnapshotId"] = snapshot_id
            result["Status"] = "DELETE_REQUESTED"

            results.append(result)

        else:
            raise ValueError(
                "Invalid action. Use report or cleanup."
            )

    logger.info("Execution completed: %s", results)

    return {
        "action": action,
        "total_volumes_found": len(volumes),
        "processed_volumes": len(results),
        "results": results
    }
