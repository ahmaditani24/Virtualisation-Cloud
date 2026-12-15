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

À compléter avec le format enregistré dans MongoDB.

## Communication entre les services

À compléter (topics RabbitMQ utilisés).

## Construire et envoyer les images

À compléter (commandes docker build et push vers Google Artifact Registry).