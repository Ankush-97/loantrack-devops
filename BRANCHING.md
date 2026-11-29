# Branching Strategy

For this repository, I followed a clean GitFlow-style branching workflow so that `main` always stays stable and every change goes through review before merging:

- `main`: Holds only tested and release-ready code. No direct commits are pushed here.
- `develop`: Integration branch where all feature branches are merged and verified together.
- `feature/*`: Separate branches created from `develop` for each part of the assignment:
  - `feature/app-and-db` (SQL schema, FastAPI backend, HTML frontend)
  - `feature/docker-compose` (Dockerfiles and docker-compose setup)
  - `feature/kubernetes` (Kubernetes manifests and deploy script)
  - `feature/docs` (Documentation and verification evidence)
- Pull Requests: Every merge into `develop` or `main` was done via a Pull Request with a summary and a self-review comment on the diff. Feature branches were kept intact for commit history.
- Tags: Tagged `v1.0.0` after verifying Docker Compose and `v1.1.0` after verifying the Kubernetes deployment.
