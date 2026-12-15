from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

compteur = 0


@app.route("/")
def accueil():
    return "Hello, ceci est un compteur. Routes : GET /api/cpt, POST /api/incr, POST /api/decr"


@app.route("/api/cpt", methods=["GET"])
def lire():
    return jsonify({"compteur": compteur})


@app.route("/api/incr", methods=["POST"])
def incr():
    global compteur
    compteur += 1
    return jsonify({"compteur": compteur})


@app.route("/api/decr", methods=["POST"])
def decr():
    global compteur
    compteur -= 1
    return jsonify({"compteur": compteur})