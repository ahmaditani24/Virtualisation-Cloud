# Application EMIoT

## Microservices

| Service | Rôle |
|---|---|
| frontend | tableau de bord web (historique par catégorie et valeurs anormales) |
| api | reçoit les mesures (POST), les publie dans RabbitMQ et renvoie les données au frontend (GET) |
| event-simulator | génère des mesures aléatoires et les envoie à l'API |
| triage | lit les mesures brutes et les redirige selon leur type |
| temperature | traite les mesures de température et détecte les anomalies |
| humidity | traite les mesures d'humidité et détecte les anomalies |
| air-quality | traite les mesures de qualité de l'air et détecte les anomalies |

## Structure des données

Exemple de mesure envoyée à l'API :

```json
{
  "sensor_id": "sensor-001",
  "type": "temperature",
  "value": 24.5,
  "unit": "celsius",
  "timestamp": "2026-12-13T15:30:00Z"
}
```

Chaque service de traitement ajoute le champ `anomalie` puis enregistre la mesure dans MongoDB. MongoDB ajoute un identifiant `_id`.

Base `emiot`, une collection par type de mesure : `temperature`, `humidity`, `air_quality`.

Exemple de document enregistré :

```json
{
  "_id": "6b283b5b35970e1ff5aa0199",
  "sensor_id": "sensor-001",
  "type": "temperature",
  "value": 35,
  "unit": "celsius",
  "timestamp": "2026-12-20T11:00:00Z",
  "anomalie": true
}
```

`GET /api/measurements` renvoie les 50 dernières mesures de chaque collection, triées de la plus récente à la plus ancienne :

```json
{
  "temperature": [ ... ],
  "humidity": [ ... ],
  "air_quality": [ ... ]
}
```

## Communication entre les services

Les services communiquent avec RabbitMQ grâce à un exchange de type `topic` appelé `emiot`.

| Service | Lit (routing key) | Publie (routing key) |
|---|---|---|
| api | - | `sensor.raw` |
| triage | `sensor.raw` | `<type>.<sensor_id>` (ex : `temperature.sensor-001`) |
| temperature | `temperature.*` | - |
| humidity | `humidity.*` | - |
| air-quality | `air_quality.*` | - |

```mermaid
flowchart LR
    SIM[Simulateur] -->|POST /api/events| API
    API -->|sensor.raw| R([RabbitMQ exchange emiot])
    R -->|sensor.raw| TRI[Triage]
    TRI -->|temperature.*, humidity.*, air_quality.*| R
    R -->|temperature.*| T[Temperature]
    R -->|humidity.*| H[Humidity]
    R -->|air_quality.*| A[Air quality]
    T --> DB[(MongoDB)]
    H --> DB
    A --> DB
    API -->|GET /api/measurements| DB
```

## Variables d'environnement

| Service | Variable | Valeur en local |
|---|---|---|
| api | `RABBITMQ_HOST` | `rabbitmq` |
| api | `MONGO_URL` | `mongodb://mongodb:27017/` |
| triage | `RABBITMQ_HOST` | `rabbitmq` |
| temperature | `SEUIL_MIN` / `SEUIL_MAX` | `10` / `30` (°C) |
| humidity | `SEUIL_MIN` / `SEUIL_MAX` | `30` / `70` (%) |
| air-quality | `SEUIL_MIN` / `SEUIL_MAX` | `0` / `100` (indice) |
| event-simulator | `API_URL` | `http://api:5000` |

Les 3 services de traitement utilisent aussi `RABBITMQ_HOST` et `MONGO_URL`.
Une mesure est une anomalie si sa valeur est en dessous de `SEUIL_MIN` ou au-dessus de `SEUIL_MAX`.

## Construire et envoyer les images

Construction des images (depuis le dossier de chaque service) :

```
docker build -t emiot-api .
docker build -t emiot-triage .
docker build -t emiot-temperature .
docker build -t emiot-humidity .
docker build -t emiot-air-quality .
docker build -t emiot-simulator .
```

Lancement en local sur un réseau Docker commun :

```
docker network create emiot-network
docker run -d --rm --name rabbitmq --network emiot-network -p 5672:5672 -p 15672:15672 rabbitmq:3.12-management
docker run -d --rm --name mongodb --network emiot-network -p 27017:27017 mongo
docker run -d --rm --name api --network emiot-network -e RABBITMQ_HOST=rabbitmq -e MONGO_URL=mongodb://mongodb:27017/ -p 5000:5000 emiot-api
docker run -d --rm --name triage --network emiot-network -e RABBITMQ_HOST=rabbitmq emiot-triage
docker run -d --rm --name temperature --network emiot-network -e RABBITMQ_HOST=rabbitmq -e MONGO_URL=mongodb://mongodb:27017/ -e SEUIL_MIN=10 -e SEUIL_MAX=30 emiot-temperature
docker run -d --rm --name humidity --network emiot-network -e RABBITMQ_HOST=rabbitmq -e MONGO_URL=mongodb://mongodb:27017/ -e SEUIL_MIN=30 -e SEUIL_MAX=70 emiot-humidity
docker run -d --rm --name air-quality --network emiot-network -e RABBITMQ_HOST=rabbitmq -e MONGO_URL=mongodb://mongodb:27017/ -e SEUIL_MIN=0 -e SEUIL_MAX=100 emiot-air-quality
docker run --rm --network emiot-network -e API_URL=http://api:5000 emiot-simulator
```

Envoi vers Google Artifact Registry : 

```
gcloud auth activate-service-account student@polytech-dijon.iam.gserviceaccount.com --key-file="./student.json"
gcloud config set project polytech-dijon
gcloud auth configure-docker europe-west1-docker.pkg.dev

REGISTRE=europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon
docker tag emiot-api $REGISTRE/emiot-api:itani
docker push $REGISTRE/emiot-api:itani
```

Même chose pour `emiot-triage`, `emiot-temperature`, `emiot-humidity`, `emiot-air-quality`, `emiot-simulator` et `emiot-frontend`.

Vérification :

```
gcloud artifacts docker images list $REGISTRE --include-tags
```