"""Booking function: check the request, save the slot once, leave a message for the text function."""
import base64
import json
import os
import uuid
from datetime import datetime

import boto3
from boto3.dynamodb.conditions import Attr

CLINICS = ["Harbour Street", "Mill Lane", "Orchard Road", "Station View"]
table = boto3.resource("dynamodb").Table(os.environ["TABLE"])
queue = boto3.client("sqs")


def log(level, message, **more):
    print(json.dumps({"service": "booking", "level": level, "message": message, **more}))


def reply(status, data):
    return {"statusCode": status, "headers": {"content-type": "application/json"}, "body": json.dumps(data)}


def read_body(event):
    text = event.get("body") or ""
    try:
        if event.get("isBase64Encoded"):
            text = base64.b64decode(text).decode()
        data = json.loads(text)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def problems(booking):
    found = []
    if booking.get("clinic") not in CLINICS:
        found.append("choose one of our clinics")
    try:
        datetime.strptime(booking.get("slot") or "", "%Y-%m-%dT%H:%M")
    except (TypeError, ValueError):
        found.append("slot must look like 2027-01-11T09:40")
    return found


def lambda_handler(event, context):
    request_id = context.aws_request_id
    # API Gateway has already checked the token. Never take the patient from the body.
    patient = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
    booking = read_body(event)
    if booking is None:
        return reply(400, {"error": "send a JSON object", "problems": ["send a JSON object"]})
    found = problems(booking)
    if found:
        return reply(400, {"error": "check these", "problems": found})

    row = {"clinic": booking["clinic"], "slot": booking["slot"], "patient": patient, "booking_id": uuid.uuid4().hex[:8]}
    try:
        table.put_item(Item=row, ConditionExpression=Attr("slot").not_exists())
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        log("INFO", "slot is not free", request_id=request_id, slot=row["slot"])
        return reply(409, {"error": "slot is not free"})
    log("INFO", "booking saved", request_id=request_id, booking_id=row["booking_id"], slot=row["slot"])

    message = {"booking_id": row["booking_id"], "kind": "booked", "slot": row["slot"], "request_id": request_id}
    try:
        queue.send_message(QueueUrl=os.environ["QUEUE_URL"], MessageBody=json.dumps(message))
    except Exception as error:  # the booking is safe, so the patient still gets a yes
        log("ERROR", "text not queued", request_id=request_id, booking_id=row["booking_id"], reason=type(error).__name__)
    return reply(200, {"message": "booked", "booking_id": row["booking_id"]})
