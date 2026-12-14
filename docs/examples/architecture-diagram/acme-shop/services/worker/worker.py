"""The fulfilment worker: takes placed orders off the queue, writes the invoice, emails the customer."""
import json
import os

import boto3
import psycopg2
import requests

sqs = boto3.client("sqs")
s3 = boto3.client("s3")
db = psycopg2.connect(os.environ["DATABASE_URL"])


def handle(order_id):
    with db.cursor() as cur:
        cur.execute("select customer_email, total from orders where id = %s", (order_id,))
        email, total = cur.fetchone()
    s3.put_object(Bucket=os.environ["INVOICE_BUCKET"], Key=f"{order_id}.pdf", Body=b"...")
    requests.post(f"{os.environ['INITECH_MAIL_URL']}/send", json={"to": email, "template": "order-confirmed"},
                  headers={"Authorization": f"Bearer {os.environ['INITECH_MAIL_KEY']}"}, timeout=10)


while True:
    messages = sqs.receive_message(QueueUrl=os.environ["ORDERS_QUEUE_URL"], WaitTimeSeconds=20)
    for message in messages.get("Messages", []):
        handle(json.loads(message["Body"])["orderId"])
        sqs.delete_message(QueueUrl=os.environ["ORDERS_QUEUE_URL"], ReceiptHandle=message["ReceiptHandle"])
