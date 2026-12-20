import json
import os

import pika
import pymongo

RABBITMQ_HOST = os.environ["RABBITMQ_HOST"]
MONGO_URL = os.environ["MONGO_URL"]
SEUIL_MIN = float(os.environ["SEUIL_MIN"])
SEUIL_MAX = float(os.environ["SEUIL_MAX"])

client = pymongo.MongoClient(MONGO_URL)
db = client["emiot"]
collection = db["air_quality"]

connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
channel = connection.channel()
channel.exchange_declare(exchange="emiot", exchange_type="topic")
channel.queue_declare(queue="air_quality")
channel.queue_bind(exchange="emiot", queue="air_quality", routing_key="air_quality.*")


def callback(ch, method, properties, body):
    mesure = json.loads(body)
    if mesure["value"] < SEUIL_MIN or mesure["value"] > SEUIL_MAX:
        mesure["anomalie"] = True
    else:
        mesure["anomalie"] = False
    collection.insert_one(mesure)
    print("qualite de l'air enregistree :", mesure["value"], "anomalie :", mesure["anomalie"])


channel.basic_consume(queue="air_quality", on_message_callback=callback, auto_ack=True)
print("Service qualite de l'air en attente de messages")
channel.start_consuming()