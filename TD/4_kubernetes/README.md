# TD4 - Kubernetes

Ahmad ITANI

## 1. Namespace

J'ai créé mon namespace `ahmad` et je l'ai mis par défaut :

```
kubectl create namespace ahmad
kubectl config set-context --current --namespace=ahmad
```

## 2. Pod

Fichier : `pod.yaml` (image kuard, port 8080)

```
kubectl apply -f pod.yaml
kubectl port-forward kuard 8080:8080
```

L'appli est accessible sur http://localhost:8080.

```mermaid
flowchart LR
    Navigateur --> PF[kubectl port-forward] --> API[API Server] --> Kubelet --> Pod[Pod kuard :8080]
```

Le navigateur ne peut pas joindre le pod directement car son IP est interne au cluster.
Le port-forward crée un tunnel entre mon PC et le pod en passant par l'API Server.

## 3. ReplicaSet

Fichier : `replicaset.yaml` (1 réplica)

Quand je supprime le pod `kuard-rs-tx964`, un nouveau pod `kuard-rs-6tg4s` est créé
tout de suite. Le ReplicaSet doit toujours avoir 1 pod qui tourne, donc il en recrée un.

Le pod `kuard` créé à la main n'est pas recréé s'il disparaît (je l'ai vu quand le
cluster a remplacé un nœud : mes pods seuls ont disparu, mais pas ceux du ReplicaSet).

## 4. Service

```
kubectl expose replicaset kuard-rs
kubectl scale replicaset kuard-rs --replicas=3
kubectl port-forward svc/kuard-rs 8080:8080
```

Le Service trouve les pods grâce aux labels `app=frontend` et `soft=nginx`.
Après le scale, il a 3 endpoints (les 3 pods).

```mermaid
flowchart LR
    Navigateur --> PF[kubectl port-forward svc/kuard-rs] --> API[API Server] --> Pod1[Pod 1]
    Service[Service kuard-rs] -.-> Pod1
    Service -.-> Pod2[Pod 2]
    Service -.-> Pod3[Pod 3]
```

En rechargeant la page, c'est toujours le même pod qui répond : le port-forward choisit
un seul pod du Service, il ne répartit pas la charge.

## 5. Liveness probe

Fichier : `pod-liveness.yaml` (sonde HTTP sur `/healthy` toutes les 10 s, 3 échecs max)

**Que se passe-t-il ?** Quand je clique sur "Fail" dans kuard, `/healthy` renvoie 500.
Après 3 échecs, Kubernetes redémarre le conteneur (RESTARTS passe à 1).
Le pod reste le même, seul le conteneur redémarre.

## 6. Requests & limits

Fichier : `pod-resources.yaml` (50m CPU et 128Mi de mémoire, en requests et en limits)

- **QoS :** `Guaranteed`, car requests = limits.
- **Vérification :** `kubectl get pod kuard-resources -o jsonpath="{.status.qosClass}"`
  (ou la ligne `QoS Class` dans `kubectl describe pod`).
- **Que se passe-t-il ?** Quand j'alloue 500 MiB dans kuard, le conteneur dépasse sa
  limite et ne répond plus. La liveness probe échoue (timeout) et Kubernetes
  redémarre le conteneur.

## 7. Front-end du TD3

J'ai mis mon image du TD3 sur le registre avec le tag `ahmad_itani` :

```
docker tag mon-frontend:latest europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon/frontend-2026:ahmad_itani
docker push europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon/frontend-2026:ahmad_itani
```

Puis je l'ai lancée sur le cluster avec `frontend.yaml` :

```
kubectl apply -f frontend.yaml
kubectl port-forward frontend 8080:80
```

Ma page s'affiche sur http://localhost:8080 (port 80 dans le conteneur car c'est nginx).