#!/usr/bin/env bash
set -euo pipefail

echo "1. Building container images directly inside Minikube..."
minikube image build -t loantrack-backend:v1 ./backend
minikube image build -t loantrack-backend:v2 ./backend
minikube image build -t loantrack-frontend:v1 ./frontend

echo "2. Applying Kubernetes manifests in namespace 'loantrack'..."
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-configmap.yaml
if [ -f k8s/02-secret.yaml ]; then
  kubectl apply -f k8s/02-secret.yaml
else
  echo "k8s/02-secret.yaml not found, applying secret.example.yaml..."
  kubectl apply -f k8s/secret.example.yaml
fi
kubectl apply -f k8s/03-postgres-statefulset.yaml
kubectl apply -f k8s/04-backend-deployment.yaml
kubectl apply -f k8s/05-frontend-deployment.yaml

echo "3. Waiting for pods to become ready..."
kubectl rollout status statefulset/postgres -n loantrack --timeout=180s
kubectl rollout status deployment/backend -n loantrack --timeout=180s
kubectl rollout status deployment/frontend -n loantrack --timeout=180s

echo "4. Deployment complete! Current resources in 'loantrack':"
kubectl get all -n loantrack

echo ""
echo "Access the application at:"
minikube service frontend -n loantrack --url
