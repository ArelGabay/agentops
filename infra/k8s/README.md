# AgentOps Local Kubernetes

This folder contains local Kubernetes manifests for running AgentOps as a small multi-service stack.

The Kubernetes setup is local-first. It is intended for learning, review, and portfolio demonstration. It does not use AWS EKS yet.

## Architecture

The local cluster runs:

- `agentops-postgres`: PostgreSQL 16 database
- `agentops-backend`: FastAPI backend
- `agentops-frontend`: Nginx-served React frontend

Local ports:

- frontend: `http://127.0.0.1:30080`
- backend: `http://127.0.0.1:30081`

## Prerequisites

Use Docker Desktop Kubernetes, `kind`, or `minikube`.

The current local workflow was verified with Docker Desktop Kubernetes.

You also need local images built before applying the manifests:

```bash
docker build -t agentops-backend:local ./backend

docker build \
  --build-arg VITE_API_BASE_URL=http://127.0.0.1:30081 \
  -t agentops-frontend:local \
  ./frontend
```

The frontend API URL is baked into the Vite production build, so rebuild the
frontend image whenever the backend URL changes.

## Apply Manifests

From the repository root:

```bash
kubectl apply -f infra/k8s/namespace.yaml
kubectl apply -f infra/k8s/configmap.yaml
kubectl apply -f infra/k8s/secret.example.yaml
kubectl apply -f infra/k8s/postgres.yaml
kubectl apply -f infra/k8s/backend-deployment.yaml
kubectl apply -f infra/k8s/backend-service.yaml
kubectl apply -f infra/k8s/frontend-deployment.yaml
kubectl apply -f infra/k8s/frontend-service.yaml
```

The included `ingress.yaml` is optional. The default local review path uses
NodePort services because it works without installing an ingress controller.

## Verify

```bash
kubectl get pods -n agentops
kubectl get services -n agentops
curl http://127.0.0.1:30081/health
```

Expected services:

- `agentops-frontend` on `30080`
- `agentops-backend` on `30081`
- `agentops-postgres` inside the cluster

Expected backend health response:

```json
{"status":"ok","service":"agentops-api","version":"0.1.0"}
```

## Database Setup

Run migrations:

```bash
kubectl exec -n agentops deployment/agentops-backend -- alembic upgrade head
```

Seed demo data:

```bash
kubectl exec -n agentops deployment/agentops-backend -- python -m app.utils.seed_demo_data
```

If demo data already exists, the seed command refuses to overwrite it. Use
`--reset` only when you intentionally want to replace known demo rows:

```bash
kubectl exec -n agentops deployment/agentops-backend -- python -m app.utils.seed_demo_data --reset
```

## Local URLs

Frontend:

```txt
http://127.0.0.1:30080
```

Backend health:

```txt
http://127.0.0.1:30081/health
```

## Notes

- `secret.example.yaml` is safe local demo config. Do not commit real secrets.
- The local Postgres manifest is not production storage.
- AWS production-style deployment should use RDS PostgreSQL instead of the local Postgres pod.
- `ingress.yaml` is included as an optional starting point, but NodePort is the verified local path.
- EKS is intentionally out of scope for this milestone to keep cost and complexity low.
