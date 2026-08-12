AWS Serverless Image Processing System — Final Project Explanation
1. Project Overview

Project: Serverless Image Processing System

Goal: Automatically process an image whenever it is uploaded to Amazon S3, detect faces using Amazon Rekognition, store the processing metadata in DynamoDB, and send a notification through SNS.

AWS services used
Service	Purpose
Amazon S3	Stores uploaded images
Amazon EventBridge	Detects the S3 object-created event
AWS Step Functions	Orchestrates the complete workflow
AWS Lambda	Processes the image and calls Rekognition
Amazon Rekognition	Detects faces in the image
Amazon DynamoDB	Stores image-processing metadata
Amazon SNS	Sends email notification
AWS CloudFormation / SAM	Creates and manages infrastructure
2. Architecture

The overall architecture is:

                         USER
                          │
                          │ Upload image
                          ▼
                 ┌─────────────────┐
                 │   Amazon S3     │
                 │  Image Bucket   │
                 └────────┬────────┘
                          │
                    Object Created
                          │
                          ▼
                 ┌─────────────────┐
                 │ Amazon          │
                 │ EventBridge     │
                 └────────┬────────┘
                          │
                    StartExecution
                          │
                          ▼
              ┌──────────────────────┐
              │   AWS Step Functions │
              │                      │
              │  1. ProcessImage     │
              │  2. StoreMetadata    │
              │  3. SendNotification │
              └──────────┬───────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ AWS Lambda      │
                │ process_image   │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ Amazon          │
                │ Rekognition     │
                │ DetectFaces     │
                └────────┬────────┘
                         │
                    Result
                         │
                         ▼
                ┌─────────────────┐
                │   DynamoDB      │
                │ Image Metadata  │
                └─────────────────┘

                         │
                         │ Notification
                         ▼
                ┌─────────────────┐
                │      SNS        │
                │ Email           │
                └─────────────────┘
3. Complete Workflow
Step 1 — Image upload

The user uploads an image:

multiple-faces.jpg

to the S3 bucket.

Example:

s3://serverless-image-processing-imagebucket-j28gn5agddx7/

S3 generates an Object Created event.

Step 2 — EventBridge detects the upload

EventBridge receives the S3 event.

The event contains information such as:

{
  "source": "aws.s3",
  "detail-type": "Object Created",
  "detail": {
    "bucket": {
      "name": "serverless-image-processing-imagebucket..."
    },
    "object": {
      "key": "multiple-faces.jpg"
    }
  }
}

EventBridge starts the Step Functions state machine.

4. Step Functions

Step Functions is the orchestrator.

Our state machine contains three major states:

ProcessImage
     ↓
StoreMetadata
     ↓
SendNotification

This is important because Step Functions coordinates the services instead of putting everything inside one Lambda function.

5. ProcessImage — Lambda + Rekognition

The first state invokes Lambda.

Lambda receives:

bucket
key

For example:

bucket = serverless-image-processing-imagebucket-j28gn5agddx7
key    = multiple-faces.jpg

Lambda uses Boto3 to call:

rekognition.detect_faces()

Rekognition analyzes the image.

For example, if there are three people:

{
  "faceDetected": true,
  "faceCount": 3
}

The Lambda returns the processing result to Step Functions.

6. Multiple Face Detection

Your project supports multiple faces automatically.

For example:

Image
 ├── Face 1
 ├── Face 2
 └── Face 3

Rekognition returns three face details.

Lambda calculates:

face_count = len(response["FaceDetails"])

Therefore:

FaceDetected = true
FaceCount = 3

If no face exists:

FaceDetected = false
FaceCount = 0
7. StoreMetadata — DynamoDB

The second Step Functions state stores the result in DynamoDB.

Example record:

{
  "ImageKey": "multiple-faces.jpg",
  "Bucket": "serverless-image-processing-imagebucket-j28gn5agddx7",
  "FaceDetected": true,
  "FaceCount": 3,
  "Status": "COMPLETED",
  "ProcessedAt": "2026-08-12T..."
}

Your actual test already proved this part works because DynamoDB returned:

FaceDetected = true
FaceCount    = 1
Status       = COMPLETED
8. Why ResultPath: null?

This was an important issue we fixed during your project.

DynamoDB returns its own API response.

Without ResultPath handling, Step Functions could replace:

$.processingResult

with the DynamoDB response.

Then SNS couldn't find:

$.processingResult.key

We therefore used:

"ResultPath": null

This tells Step Functions:

Execute the DynamoDB task, but don't replace my existing workflow data with the DynamoDB response.

So the original processing result remains available to the SNS state.

9. SendNotification — SNS

The final Step Functions state publishes a message to SNS.

Example:

Image: multiple-faces.jpg
Face Detected: true
Face Count: 3
Status: COMPLETED

SNS then delivers the notification to the confirmed email subscription.