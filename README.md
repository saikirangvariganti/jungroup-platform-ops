# jungroup-platform-ops

Platform engineering POC demonstrating AWS EKS + GCP GKE multi-cloud operations, ArgoCD GitOps, Helm chart standardisation, OpenTelemetry observability, and automated incident response — for Jun Group's polyglot Ruby/Elixir/Python environment.

## Architecture

```
jungroup-platform-ops/
├── terraform/
│   └── modules/
│       └── eks-gke/          # Shared Terraform for AWS EKS + GCP GKE provisioning
├── .github/
│   └── workflows/
│       ├── ci-pipeline.yml   # Build → scan → push for multi-language services
│       └── dr-failover.yml   # Automated disaster recovery: RDS cross-region + Route53
├── argocd/
│   └── apps/
│       ├── platform-services.yaml   # ApplicationSet: all services auto-discovered
│       └── keda-scaler.yaml         # KEDA ScaledObjects for ad-traffic autoscaling
├── helm/
│   └── platform-base/
│       ├── Chart.yaml
│       ├── values.yaml              # Default values (CPU/memory/replicas/HPA)
│       └── templates/               # Deployment, Service, HPA, PDB, ServiceMonitor
├── observability/
│   ├── otel-collector.yaml          # OpenTelemetry Collector DaemonSet config
│   └── grafana-dashboard.json       # SLO dashboard: MTTR, error budget, on-call metrics
└── tests/
    └── test_structure.py
```

## What This Demonstrates

| Capability | Implementation |
|---|---|
| Multi-cloud K8s | Terraform provisioning for both AWS EKS and GCP GKE with shared variable interface |
| ArgoCD GitOps | ApplicationSet auto-discovers all services from `helm/` directory; sync on PR merge |
| Helm standardisation | `platform-base` chart with sensible defaults; services override only what they need |
| OpenTelemetry | DaemonSet OTel Collector ingesting Ruby (OTLP), Elixir (OTLP), Python (OTLP) traces |
| KEDA autoscaling | ScaledObject driven by SQS queue depth for ad-serving traffic spikes |
| DR automation | GitHub Actions workflow: RDS cross-region restore + Route53 health-check failover |
| Grafana dashboards | SLO panels: p99 latency, availability error budget, MTTR, deployment frequency |

## Quick Start

```bash
# Provision EKS
cd terraform/modules/eks-gke
terraform init && terraform plan -var="cloud=aws" -var="cluster_name=jungroup-prod"

# Deploy with ArgoCD
kubectl apply -f argocd/apps/platform-services.yaml

# Check KEDA autoscaling
kubectl get scaledobjects -n ad-serving

# Run tests
pip install pytest pyyaml && pytest tests/ -v
```

## Key Design Decisions

- **Helm platform-base**: all services inherit CPU requests (100m), memory limits (512Mi), liveness probes, PodDisruptionBudget, and ServiceMonitor from the base chart — enforces consistency across Ruby, Elixir, Python services
- **OpenTelemetry DaemonSet**: collector runs per-node, scrapes OTLP from all language runtimes, exports to Grafana Tempo (traces), Prometheus (metrics), Loki (logs) — single agent replaces per-language APM SDKs
- **DR runbook in GitHub Actions**: triggered on PagerDuty P1 alert webhook; idempotent — safe to run multiple times; posts Slack notification with recovery status

## Author

Sai Kiran Goud Variganti — [github.com/saikirangvariganti](https://github.com/saikirangvariganti)
