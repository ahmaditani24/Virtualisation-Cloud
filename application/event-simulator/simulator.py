import os
import random
from datetime import datetime, timezone

import requests

API_URL = os.environ["API_URL"]

unites = {"temperature": "celsius", "humidity": "percent", "air_quality": "aqi"}

type_mesure = random.choice(list(unites))

if type_mesure == "temperature":
    valeur = round(random.uniform(0, 40), 1)
elif type_mesure == "humidity":
    valeur = round(random.uniform(10, 90), 1)
else:
    valeur = random.randint(0, 200)

evenement = {
    "sensor_id": "sensor-00" + str(random.randint(1, 5)),
    "type": type_mesure,
    "value": valeur,
    "unit": unites[type_mesure],
    "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
}

reponse = requests.post(API_URL + "/api/events", json=evenement)
print(evenement)
print(reponse.status_code)