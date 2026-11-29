# AI Usage Log

I designed the 3-tier architecture, set up the local Windows + Docker Desktop + Minikube environment, configured Git branching/PR workflows, and ran all Docker and Kubernetes verification steps myself. I used Gemini as a reference assistant to speed up boilerplate templates and double-check YAML syntax.

| Task | AI Tool | Used As-Is | Modified / Written Myself & Why |
| :--- | :--- | :--- | :--- |
| FastAPI Backend & SQL Schema | Gemini | Basic FastAPI endpoint skeleton | Wrote and verified the `loans` schema, added `served_by_pod` hostname in API responses to verify load balancing across K8s pods, and tested retry logic locally |
| Dockerfiles & Docker Compose | Gemini | Multi-stage Dockerfile structure | Fixed `requirement.txt` filename mismatch, adjusted non-root user permissions (`appuser` and `nginx`), and verified image size stayed under 300 MB |
| Kubernetes Manifests & `deploy.sh` | Gemini | Initial YAML structure for Deployments & StatefulSet | Updated backend replicas to `2`, fixed YAML indentation in `01-configmap.yaml`, and changed image build commands to `minikube image build` |
| Troubleshooting & Docs (`ISSUES.md`, `EVIDENCE.md`) | Gemini | Markdown formatting help | Documented the actual errors I hit on my local Windows machine along with my own terminal outputs and UI screenshots |

### Where AI Suggested Something Wrong & How I Fixed It
1. **Minikube Image Build Method:** The initial suggestion was to run `eval $(minikube -p minikube docker-env)` and `docker build`, which did not persist across Git Bash sessions on Windows and caused pods to fail with `ImagePullBackOff`. I checked pod status with `kubectl get pods -n loantrack` and switched to `minikube image build`, which built the images directly inside Minikube.
2. **Backend Replica Count:** The first draft of `04-backend-deployment.yaml` had `replicas: 1` instead of `2` as required in Part D1. I caught this before applying the manifest and changed it to `replicas: 2`.
