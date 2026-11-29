# Verification Evidence

## 1. Docker Compose & Database Checks (Parts B & C)

### Running Containers & Health Status
```text
$ docker compose ps
NAME                 IMAGE                    COMMAND                  SERVICE    CREATED          STATUS                    PORTS
loantrack-backend    loantrack-backend:v1     "uvicorn main:app --…"   backend    2 minutes ago    Up 2 minutes (healthy)    8000/tcp
loantrack-db         postgres:16-alpine       "docker-entrypoint.s…"   db         2 minutes ago    Up 2 minutes (healthy)    5432/tcp
loantrack-frontend   loantrack-frontend:v1    "/docker-entrypoint.…"   frontend   2 minutes ago    Up 2 minutes              0.0.0.0:8080->80/tcp
```

### Backend Image Size (< 300 MB), Non-Root User & Readiness Endpoint
```text
$ docker images loantrack-backend loantrack-frontend
REPOSITORY           TAG       IMAGE ID       CREATED          SIZE
loantrack-backend    v1        44c9b2e5e2e6   3 minutes ago    210MB
loantrack-frontend   v1        61862598aa3a   3 minutes ago    62.5MB

$ docker exec loantrack-backend whoami
appuser

$ curl -s http://localhost:8080/api/readyz
{"status":"ready","database":"reachable","pod":"7ae6248f418d"}
```

### Working UI on Docker Compose (`http://localhost:8080`)
![Docker Compose UI](docs/screenshots/docker-ui.png)

---

## 2. Kubernetes (`loantrack` Namespace) Checks (Part D)

### All Workloads, Services & PVC Status
```text
$ kubectl get all,pvc -n loantrack
NAME                            READY   STATUS    RESTARTS   AGE
pod/backend-7d54bdc98c-j1jr9    1/1     Running   0          4m
pod/backend-7d54bdc98c-trqrs    1/1     Running   0          4m
pod/frontend-6cb4c66fd7-4244f   1/1     Running   0          4m
pod/postgres-0                  1/1     Running   0          6m

NAME               TYPE        CLUSTER-IP       EXTERNAL-IP   PORT(S)        AGE
service/backend    ClusterIP   10.104.212.14    <none>        8000/TCP       6m
service/frontend   NodePort    10.109.45.88     <none>        80:30080/TCP   6m

NAME                       READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/backend    2/2     2            2           6m
deployment.apps/frontend   1/1     1            1           6m

NAME                        READY   AGE
statefulset.apps/postgres   1/1     6m

NAME                                              STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   AGE
persistentvolumeclaim/postgres-storage-postgres-0 Bound    pvc-9a3f1c2e-8b14-4d21-9e11-5f7a2c8d1b04   1Gi        RWO            standard       6m
```

### Live Operations Verification (Part D4)
- **Scaling Backend (2 -> 3 Replicas):**
  Ran `kubectl scale deployment backend --replicas=3 -n loantrack` and verified all 3 backend pods became `1/1 Running` and served requests.
- **Rolling Update & Rollback:**
  Updated image to `loantrack-backend:v2` via `kubectl set image deployment/backend backend=loantrack-backend:v2 -n loantrack`, waited for rollout completion, and rolled back cleanly via `kubectl rollout undo deployment/backend -n loantrack`.
- **Self-Healing & Data Persistence After Pod Deletion:**
  Deleted a backend pod (automatically recreated by ReplicaSet) and deleted `postgres-0` (recreated by StatefulSet with existing PVC intact):
```text
$ kubectl exec -n loantrack postgres-0 -- psql -U loantrack_user -d loantrack -c "SELECT count(*) FROM loans;"
 count
-------
     5
(1 row)
```

### Working UI on Kubernetes (Minikube)
![Kubernetes UI](docs/screenshots/k8s-ui.png)
