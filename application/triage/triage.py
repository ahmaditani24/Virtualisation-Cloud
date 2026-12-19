import json
import os

import pika

RABBITMQ_HOST = os.environ["RABBITMQ_HOST"]

connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
channel = connection.channel()
channel.exchange_declare(exchange="emiot", exchange_type="topic")

channel.queue_declare(queue="triage")
channel.queue_bind(exchange="emiot", queue="triage", routing_key="sensor.raw")


def callback(ch, method, properties, body):
    evenement = json.loads(body)
    cle = evenement["type"] + "." + evenement["sensor_id"]
    channel.basic_publish(exchange="emiot", routing_key=cle, body=body)
    print("envoye vers", cle)


channel.basic_consume(queue="triage", on_message_callback=callback, auto_ack=True)
print("Triage en attente de messages")
channel.start_consuming()