# Issues Faced During Implementation

## Issue 1: Docker Compose Could Not Connect to Docker Engine
- **Error:**
  `unable to get image 'postgres:16-alpine': error during connect: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.`
- **How I Diagnosed It:**
  Ran `docker info` and `docker ps` in Git Bash and saw that the Docker daemon pipe was unreachable.
- **Root Cause:** Docker Desktop engine had not started after enabling Virtual Machine Platform and rebooting Windows.
- **Fix:** Opened Docker Desktop, waited until the bottom-left status turned green (`Engine running`), and re-ran `docker compose up --build -d`.

## Issue 2: YAML Parsing Error in `01-configmap.yaml`
- **Error:**
  `error converting YAML to JSON: yaml: control characters are not allowed` followed by `did not find expected key` near the end of the SQL block.
- **How I Diagnosed It:**
  Inspected `k8s/01-configmap.yaml` line by line in `vim`.
- **Root Cause:** A hidden control character got pasted into the file, and the closing `);` of the `CREATE TABLE` statement was at column 0 instead of being indented under `001_init.sql: |`.
- **Fix:** Re-created `k8s/01-configmap.yaml` cleanly with proper 4-space indentation for the embedded SQL script and applied it with `kubectl apply`.

## Issue 3: `ImagePullBackOff` on Backend and Frontend Pods
- **Error:**
  `postgres-0` reached `1/1 Running`, while backend and frontend pods were stuck in `ErrImagePull` / `ImagePullBackOff`.
- **How I Diagnosed It:**
  Checked `kubectl get pods -n loantrack` and verified `imagePullPolicy: IfNotPresent` was looking for `loantrack-backend:v1` inside Minikube.
- **Root Cause:** The Docker images had been built on the host Docker daemon rather than inside Minikube's container runtime.
- **Fix:** Ran `minikube image build -t loantrack-backend:v1 ./backend` (along with `:v2` and `frontend:v1`) and deleted the stuck pods so the Deployments recreated them cleanly.
