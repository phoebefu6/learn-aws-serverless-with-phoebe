"""Text function: send each text once, and report only the messages that failed. It writes to the log, no real texts."""
import json
import os
import time

import boto3
from boto3.dynamodb.conditions import Attr

table = boto3.resource("dynamodb").Table(os.environ["TABLE"])


def log(level, message, **more):
    print(json.dumps({"service": "texts", "level": level, "message": message, **more}))


def is_new(key):
    """Save the key. False if it was already there."""
    try:
        table.put_item(Item={"text_key": key, "expires": int(time.time()) + 7 * 24 * 3600},
                       ConditionExpression=Attr("text_key").not_exists())
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return False
    return True


def handle(record):
    message = json.loads(record["body"])
    key = f"{message['booking_id']}:{message['kind']}"
    about = {"request_id": message.get("request_id"), "text_key": key}
    if is_new(key):
        # A real text company would be called here. If that call failed, you would remove the key again (session 3).
        log("INFO", "TEXT SENT", **about)
    else:
        log("INFO", "skipped, already sent", **about)


def lambda_handler(event, context):
    failed = []
    for record in event["Records"]:
        try:
            handle(record)
        except Exception as error:
            log("ERROR", "cannot handle message", message_id=record["messageId"], reason=type(error).__name__)
            failed.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failed}
