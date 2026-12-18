# DevOps CI/CD Project: Flask app on Kubernetes with GitOps and Monitoring

An end-to-end DevOps pipeline: a containerized Python API is tested, scanned, built and pushed by **GitHub Actions**, deployed to **Kubernetes** with **Helm**, kept in sync by **ArgoCD** (GitOps), and monitored with **Prometheus** and **Grafana**.

## Architecture

```mermaid
flowchart LR
  Dev[Developer] -->|git push / PR| GH[GitHub]
  GH --> CI[GitHub Actions]
  CI -->|flake8 + pytest| T[Tests]
  CI -->|Gitleaks| S[Secret scan]
  CI -->|Trivy| V[Image scan]
  CI -->|push image| R[(GHCR / AWS ECR)]
  CI -->|bump image tag| GH
  GH -->|watches helm/| A[ArgoCD]
  A -->|sync| K[Kubernetes cluster]
  K --> App[Flask pods + HPA]
  P[Prometheus] -->|scrape /metrics| App
  G[Grafana] --> P
```

## Tools used

| Area | Tools |
|---|---|
| Language | Python 3.12, Flask, Gunicorn |
| Containers | Docker (multi-stage, non-root), Docker Compose |
| CI | GitHub Actions, flake8, pytest |
| Security | Trivy (image CVEs), Gitleaks (secrets) |
| Registry | GitHub Container Registry (ECR optional) |
| Orchestration | Kubernetes (kind locally, EKS on AWS), Helm, HPA |
| GitOps / CD | ArgoCD |
| Observability | Prometheus, Grafana |

## Quick start (local, no cloud cost)

```bash
make install && make test      # unit tests
make up                        # app :8080, Prometheus :9090, Grafana :3000 (admin/admin)
curl localhost:8080/health
curl -X POST localhost:8080/items -H 'Content-Type: application/json' -d '{"name":"demo"}'
make down
```

## Deploy to Kubernetes locally (kind + Helm)

```bash
make cluster      # kind create cluster
make deploy       # build image, load into kind, helm install
kubectl -n devops-app get pods
kubectl -n devops-app port-forward svc/devops-app 8080:80
```

## GitOps with ArgoCD

```bash
make argocd
# edit argocd/application.yaml: set repoURL to your fork
kubectl apply -f argocd/application.yaml
```

On every merge to `main`, CI pushes a new image tagged with the commit SHA and commits that tag into `helm/devops-app/values.yaml`. ArgoCD detects the change and rolls out the new version automatically (with self-heal and prune enabled).

## CI pipeline stages

1. **test**: lint and unit tests
2. **secret-scan**: Gitleaks over full git history
3. **build-scan-push**: build image, fail on HIGH/CRITICAL Trivy findings, push to GHCR on `main`, bump Helm tag

## Roadmap (AWS phase)

- [ ] Provision VPC + EKS + ECR with Terraform (see Project 2)
- [ ] Swap GHCR for ECR using GitHub OIDC (no static AWS keys)
- [ ] Install kube-prometheus-stack via Helm on EKS
- [ ] Add k6 load test and show HPA scaling in Grafana

## What I learned

_Add 3-4 honest bullets here: what broke, how you debugged it, what you would improve._
