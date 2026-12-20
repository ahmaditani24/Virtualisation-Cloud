import json
import os

import pika
import pymongo                                  # ← ajoutée
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

RABBITMQ_HOST = os.environ["RABBITMQ_HOST"]
MONGO_URL = os.environ["MONGO_URL"]             # ← ajoutée

client = pymongo.MongoClient(MONGO_URL)         # ← ajoutée
db = client["emiot"]                            # ← ajoutée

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
    envoyer(evenement)                          # (la ligne mesures[...].append a été supprimée au-dessus)
    return jsonify({"message": "ok"}), 202


@app.route("/api/measurements", methods=["GET"])
def lire():
    resultat = {}                               # ← remplace return jsonify(mesures)
    for type_mesure in mesures:
        liste = list(db[type_mesure].find().sort("timestamp", -1).limit(50))
        for mesure in liste:
            mesure["_id"] = str(mesure["_id"])
        resultat[type_mesure] = liste
    return jsonify(resultat)