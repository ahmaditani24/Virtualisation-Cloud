from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

mesures = {"temperature": [], "humidity": [], "air_quality": []}


@app.route("/api/events", methods=["POST"])
def ajouter():
    evenement = request.get_json()
    type_mesure = evenement["type"]
    if type_mesure not in mesures:
        return jsonify({"erreur": "type inconnu"}), 400
    mesures[type_mesure].append(evenement)
    return jsonify({"message": "ok"}), 202


@app.route("/api/measurements", methods=["GET"])
def lire():
    return jsonify(mesures)