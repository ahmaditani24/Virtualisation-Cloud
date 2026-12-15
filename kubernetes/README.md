# Configuration Kubernetes

Ce dossier contient les manifestes YAML pour déployer EMIoT dans le namespace du projet.

## Contenu prévu

- un Deployment (et un Service si besoin) pour chaque microservice
- RabbitMQ et MongoDB
- un CronJob qui lance le simulateur toutes les 10 secondes
- une HTTPRoute pour exposer le frontend et l'API

## Schéma

À compléter.

## Détails de l'implémentation

À compléter.

## Résultat de la commande

```
kubectl get httproute,deploy,pod,svc,cm,secret,rs
```

À compléter une fois l'application déployée.