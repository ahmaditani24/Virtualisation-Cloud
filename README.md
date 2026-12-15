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

À compléter au fur et à mesure.

## Architecture

À compléter (schéma de l'infrastructure et de l'architecture globale).

## Difficultés rencontrées

À compléter.

## Améliorations possibles

À compléter.