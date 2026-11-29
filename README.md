# LoanTrack — 3-Tier Mortgage Loan Tracker

LoanTrack is a containerized 3-tier web application (**Nginx Frontend + FastAPI Backend + PostgreSQL Database**) built and deployed locally on **Docker Compose** and **Kubernetes (Minikube)** without using any cloud services.

## Tool Versions Used
- **Operating System:** Windows 11 (Git Bash / WSL2)
- **Git:** `2.54.0`
- **Docker:** `29.9.3`
- **kubectl:** `v1.36.1`
- **Minikube:** `v1.39.0`

## System Architecture

```text
  [ User Browser ]
         |
         |  HTTP :8080 (Docker Compose) / NodePort :30080 (Kubernetes)
         v
  +-----------------------+

  |   Frontend (Nginx)    |  Serves HTML/JS UI & proxies /api/* -> backend:8000
  +-----------------------+
         |
         |  Internal Service DNS (http://backend:8000)
         v
  +-----------------------+

  |   Backend (FastAPI)   |  ThreadedConnectionPool + retry backoff (/healthz, /readyz)
  +-----------------------+
         |
         |  Internal Service DNS (db:5432) via ConfigMap + Secret
         v
  +-----------------------+

  |   PostgreSQL 16       |  StatefulSet + 1Gi PVC + auto-run 001_init.sql
  +-----------------------+
```

## Repository Layout
```text
├── backend/                # FastAPI app (main.py), requirements.txt, multi-stage Dockerfile
├── frontend/               # Static HTML/JS UI, nginx.conf reverse proxy, multi-stage Dockerfile
├── db/migrations/          # 001_init.sql schema and seed data (5 initial loans)
├── k8s/                    # Kubernetes manifests (Namespace, ConfigMap, Secret example, StatefulSet, Deployments)
├── scripts/deploy.sh       # Single-command build and deploy script for Minikube
├── docker-compose.yml      # Local multi-container setup with custom bridge network & healthchecks
├── .env.example            # Template for environment variables (real .env is git-ignored)
├── BRANCHING.md            # Git branching and PR workflow documentation
├── EVIDENCE.md             # Command outputs and UI screenshots for Docker Compose & Kubernetes
├── ISSUES.md               # Real errors encountered, diagnosis, root cause, and fixes
└── AI_USAGE.md             # Transparency log of AI tool usage and manual corrections
```

## How to Run Locally

### 1. Run with Docker Compose
1. Create your local `.env` file from the example template:
   ```bash
   cp .env.example .env
   ```
2. Build and start all three services:
   ```bash
   docker compose up --build -d
   ```
3. Open `http://localhost:8080` in your browser to view and add loans.
4. Stop and remove containers when finished:
   ```bash
   docker compose down
   ```

### 2. Run on Kubernetes (Minikube)
1. Start the local Minikube cluster:
   ```bash
   minikube start --driver=docker
   ```
2. Run the single-command deployment script:
   ```bash
   ./scripts/deploy.sh
   ```
   This script builds the container images directly inside Minikube, applies all manifests in the `loantrack` namespace, waits for pods to become `Ready`, and outputs the frontend URL.

## Design Decisions
- **Base Images (`python:3.12-slim` & `nginx:1.27-alpine`):** Chosen for small image footprint (backend image is 210 MB, well below the 300 MB limit), pinned versions to prevent `:latest` drift, and non-root execution (`appuser` and `nginx`).
- **Liveness (`/healthz`) vs. Readiness (`/readyz`):** `/healthz` verifies only that the FastAPI process is running so Kubernetes does not restart healthy containers during brief DB delays, while `/readyz` verifies live PostgreSQL connectivity before routing traffic.
- **StatefulSet for PostgreSQL:** Used a `StatefulSet` with a `PersistentVolumeClaim` (1Gi) rather than a `Deployment` so the database keeps a stable pod identity (`postgres-0`) and retains all loan records across pod restarts or deletions.
- **Nginx Reverse Proxy (`/api/`):** Routes frontend API requests internally to `http://backend:8000/`, ensuring the frontend never talks to PostgreSQL directly and avoiding hardcoded host IPs.
