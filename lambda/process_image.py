import json
import boto3
from datetime import datetime, timezone

rekognition = boto3.client("rekognition")


def lambda_handler(event, context):

    print("Received event:")
    print(json.dumps(event))

    # Handle input from Step Functions
    if "bucket" in event and "key" in event:
        bucket = event["bucket"]
        key = event["key"]

    # Handle direct S3/EventBridge event
    elif "detail" in event:
        bucket = event["detail"]["bucket"]["name"]
        key = event["detail"]["object"]["key"]

    else:
        raise ValueError("Unsupported event format")

    print(f"Processing image: s3://{bucket}/{key}")

    response = rekognition.detect_faces(
        Image={
            "S3Object": {
                "Bucket": bucket,
                "Name": key
            }
        },
        Attributes=["DEFAULT"]
    )

    face_count = len(response["FaceDetails"])
    face_detected = face_count > 0

    result = {
        "bucket": bucket,
        "key": key,
        "faceDetected": face_detected,
        "faceCount": face_count,
        "status": "COMPLETED",
        "processedAt": datetime.now(timezone.utc).isoformat()
    }

    print("Processing result:")
    print(json.dumps(result))

    return result