# EMIoT - Event Manager IoT

Projet du module Virtualisation & Cloud Computing - Polytech Dijon (4A).

## Membre du groupe

- Ahmad Itani (projet réalisé en monôme)

## Le projet

EMIoT est une application de supervision de capteurs IoT. Des capteurs simulés envoient des mesures de température, d'humidité et de qualité de l'air. L'application les trie, détecte les valeurs anormales, les enregistre dans une base MongoDB et les affiche sur un tableau de bord web.

L'application est découpée en microservices conteneurisés qui communiquent via RabbitMQ (architecture pilotée par les évènements). Le déploiement se fait sur Kubernetes.

## Organisation du dépôt

- `application/` : le code de chaque microservice (un dossier par service)
- `kubernetes/` : les manifestes YAML pour déployer l'application
- `travaux-td/` : les TD et TP réalisés pendant le module

## Déroulé du projet

1. Réorganisation du dépôt : TD déplacés dans `travaux-td/`, création de `application/` et `kubernetes/`, namespace `itani`.
2. TD5 terminé avant de commencer le projet (compteur Flask + nginx déployé avec une HTTPRoute).
3. Service API : `POST /api/events` et `GET /api/measurements`.
4. L'API publie chaque mesure dans RabbitMQ avec la routing key `sensor.raw`.
5. Service triage : redirige les mesures selon leur type.
6. Services temperature, humidity et air-quality : détection des anomalies avec des seuils et enregistrement dans MongoDB.
7. L'API lit les mesures dans MongoDB pour le `GET`.
8. Simulateur d'évènements : génère une mesure aléatoire et l'envoie à l'API.

À venir : frontend, déploiement Kubernetes.

## Architecture

À compléter (schéma de l'infrastructure et de l'architecture globale).

## Difficultés rencontrées

- `pymongo` n'existe pas dans les paquets Alpine (`apk`). Pour les services qui utilisent MongoDB, j'ai pris l'image `python:3.12-alpine` et installé les bibliothèques avec `pip`.
- Les `print` des services n'apparaissaient pas dans le terminal du conteneur. Il faut lancer Python avec `-u`.
- Les conteneurs ne se trouvaient pas entre eux (`Name does not resolve`). Il faut les mettre sur le même réseau Docker et que RabbitMQ soit démarré avant les autres services.
- L'identifiant `_id` de MongoDB ne pouvait pas être renvoyé en JSON par Flask. Je le transforme en texte avec `str()`.

## Améliorations possibles

À compléter.