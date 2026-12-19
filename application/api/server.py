import json
import os

import pika
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

RABBITMQ_HOST = os.environ["RABBITMQ_HOST"]

mesures = {"temperature": [], "humidity": [], "air_quality": []}


def envoyer(evenement):
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
    channel = connection.channel()
    channel.exchange_declare(exchange="emiot", exchange_type="topic")
    channel.basic_publish(exchange="emiot", routing_key="sensor.raw", body=json.dumps(evenement))
    connection.close()


@app.route("/api/events", methods=["POST"])
def ajouter():
    evenement = request.get_json()
    type_mesure = evenement["type"]
    if type_mesure not in mesures:
        return jsonify({"erreur": "type inconnu"}), 400
    mesures[type_mesure].append(evenement)
    envoyer(evenement)
    return jsonify({"message": "ok"}), 202


@app.route("/api/measurements", methods=["GET"])
def lire():
    return jsonify(mesures)