# TD5 - Kubernetes - Déploiement d'une application

Ahmad ITANI

Application : un compteur avec un backend Flask et un frontend HTML/JS, déployés sur le cluster Kubernetes dans mon namespace `itani`.

Adresse : https://compteur-itani.polytech-dijon.dev

## 1. Backend (Flask)

Fichier : `backend/server.py`

| Route | Méthode | Rôle |
|---|---|---|
| `/` | GET | texte d'accueil avec la liste des routes |
| `/api/cpt` | GET | renvoie la valeur du compteur |
| `/api/incr` | POST | ajoute 1 |
| `/api/decr` | POST | enlève 1 |

J'ai mis `/api` devant les routes parce que la HTTPRoute envoie tout ce qui commence par `/api` vers le backend sans enlever le préfixe.
`incr` et `decr` sont en POST car elles modifient le compteur.

Test en local :

```
flask --app server.py run
curl http://localhost:5000/api/cpt
curl -X POST http://localhost:5000/api/incr
```

## 2. Conteneur du backend

Fichier : `backend/Dockerfile` (image `alpine:latest`, Flask installé avec `apk add py3-flask py3-flask-cors`)

```
docker build -t backend .
docker run --rm -p 5000:5000 backend
```

Il faut lancer Flask avec `--host=0.0.0.0`, sinon il n'écoute qu'à l'intérieur du conteneur et on ne peut pas le joindre depuis le PC.

## 3. Frontend (HTML/JS)

Fichiers : `frontend/index.html` et `frontend/app.js`

La page affiche la valeur du compteur, les boutons +1, -1 et Rafraîchir, et une zone Status ("Chargement…", "OK" ou l'erreur).

Le frontend et le backend ne sont pas sur le même port en local, donc le navigateur bloquait les requêtes. J'ai ajouté `CORS(app)` dans le backend avec `flask_cors`.

## 4. Conteneur du frontend

Fichier : `frontend/Dockerfile` (image `nginx:latest`, copie de `index.html` et `app.js` dans `/usr/share/nginx/html/`, port 80)

```
docker build -t frontend .
docker run --rm -p 8080:80 frontend
```

**Point d'entrée :** je n'ai pas mis de `CMD`, c'est celui de l'image nginx qui est utilisé : `nginx -g "daemon off;"`. Il lance nginx au premier plan pour que le conteneur reste allumé.

## 5. Images sur Artifact Registry

```
docker tag backend:latest europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon/compteur-back:itani
docker push europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon/compteur-back:itani

docker tag frontend:latest europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon/compteur-front:itani-v2
docker push europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon/compteur-front:itani-v2
```

Vérification :

```
gcloud artifacts docker images list europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon/compteur-back --include-tags
```

## 6. Déploiement sur Kubernetes

Dossier : `kubernetes/`

| Fichier | Objet |
|---|---|
| `backend-replicaset.yaml` | ReplicaSet du backend (1 replica) |
| `backend-service.yaml` | Service `compteur-backend` (port 5000) |
| `frontend-replicaset.yaml` | ReplicaSet du frontend (1 replica) |
| `frontend-service.yaml` | Service `compteur-frontend` (port 80) |
| `httproute.yaml` | HTTPRoute pour `compteur-itani.polytech-dijon.dev` |

```
kubectl apply -f .
kubectl get rs,pods,svc,httproute
```

Le Service trouve ses pods grâce au label `app` : le `selector` du Service doit être le même que le label des pods dans le ReplicaSet.

Test avant la HTTPRoute, avec deux tunnels :

```
kubectl port-forward compteur-backend-xxxxx 5000:5000
kubectl port-forward compteur-frontend-xxxxx 8080:80
```

## 7. HTTPRoute

La Gateway `default-gateway` est déjà dans le cluster. Ma HTTPRoute envoie `/api` vers le backend et le reste vers le frontend.

```mermaid
flowchart LR
    A((Utilisateur)) --> B(HTTPRoute compteur-itani.polytech-dijon.dev)
    B -->|/| svcF(Service compteur-frontend :80)
    B -->|/api| svcB(Service compteur-backend :5000)
    svcF --> F[[Pod frontend nginx]]
    svcB --> K[[Pod backend Flask]]
```

## Difficultés rencontrées

- En ajoutant CORS, j'ai écrasé les routes de `server.py` : le frontend recevait une page HTML d'erreur au lieu du JSON. J'ai remis les routes et reconstruit l'image.
- Dans `app.js`, l'adresse du backend était `http://localhost:5000`. En ligne, ça ne marche pas car le navigateur cherche le backend sur le PC du visiteur. Maintenant `API_URL` est vide en ligne (même adresse que la page) et vaut `localhost:5000` seulement en local.
- Après le changement d'image, le pod frontend gardait l'ancienne version : un ReplicaSet ne remplace pas les pods existants. J'ai poussé un nouveau tag `itani-v2`, puis supprimé le pod pour qu'il soit recréé.
- Juste après la création de la HTTPRoute, le nom de domaine n'existait pas encore (`NXDOMAIN`). Avec `nslookup ... 8.8.8.8` le nom était bien créé quelques minutes après, mais mon PC avait gardé l'ancienne réponse en mémoire. Ça marchait sur mon téléphone.