# Kubernetes Incident Investigation Agent

An educational DevOps project that deploys Google's Online Boutique
microservices application on Amazon EKS and uses a Gemini-powered
agent to investigate Kubernetes alerts.

## Project status

The core prototype was deployed and tested successfully.
AWS infrastructure and ECR repositories were subsequently removed
to avoid ongoing costs.

The implementation supports automated investigation.
Recovery remains a manual operator action.

## Problem

A failed Kubernetes rollout does not always cause a complete outage.
A replacement Pod may fail while the previous healthy replica
continues to satisfy the Deployment's availability requirement.

This project collects evidence to distinguish these situations
and recommend an appropriate next action.

## Architecture

```mermaid
flowchart TD
    App["Online Boutique on EKS"]
    Metrics["Prometheus and metric collectors"]
    Grafana["Grafana dashboards"]
    Alerts["Alertmanager"]
    Webhook["FastAPI webhook"]
    Agent["Python investigator"]
    Model["Gemini API"]
    K8s["Read-only Kubernetes API tools"]

    App --> Metrics
    Metrics --> Grafana
    Metrics --> Alerts
    Alerts --> Webhook
    Webhook --> Agent
    Agent <--> Model
    Agent <--> K8s
```

## Technology stack

| Area | Tools |
|---|---|
| Infrastructure | Terraform, Amazon EKS, VPC, IAM |
| Container images | Docker, Amazon ECR |
| Application configuration | Kubernetes, Kustomize overlays |
| Monitoring | Prometheus, Grafana, Alertmanager |
| Investigation service | Python, FastAPI, Uvicorn |
| Model integration | Google Gen AI SDK, Gemini 3.5 Flash-Lite |
| Access control | Kubernetes ServiceAccount, Role and RoleBinding |

## Implemented features

- Provisioned an EKS cluster in Mumbai with Terraform.
- Built and published application container images to ECR.
- Deployed Online Boutique using a custom Kustomize overlay.
- Verified a successful end-to-end demo checkout.
- Installed a pinned kube-prometheus-stack Helm chart.
- Created Deployment availability and image-pull alerts.
- Built a structured collector for Pods, Events and Deployments.
- Added a bounded agent loop that selects read-only diagnostic tools.
- Deployed the webhook and investigator inside EKS.
- Connected a real Alertmanager notification to an investigation.
- Restored the application manually and verified rollout completion.
- Removed billable project infrastructure after testing.

## How the agent works

The investigator uses an explicit JSON action loop.

1. The model receives an investigation request and tool descriptions.
2. It selects a permitted diagnostic tool.
3. Python validates the requested tool against an allowlist.
4. The tool reads evidence from the boutique namespace.
5. The result is returned to the model.
6. The model requests another tool or produces a final report.

The loop permits at most three tool executions and four model turns.
Repeated tool requests and unsupported actions are rejected.

This is a custom bounded agent loop, not a LangGraph implementation.

## Diagnostic tools

| Tool | Evidence |
|---|---|
| pods | Images, readiness, restarts and container waiting reasons |
| deployments | Desired, updated and available replicas; rollout conditions |
| events | Recent warning Events and their Pod identities |

Historical Events are kept separate from current workload state.
A warning associated with an existing Pod is not automatically
treated as an active failure.

## Tested incident

### Fault

Changed the payment Deployment to use the nonexistent image tag
`missing-test`.

### Observations

- The replacement Pod entered ImagePullBackOff.
- The previous payment Pod remained Ready.
- The new rollout could not complete.
- An available payment replica remained.

### Automated investigation

The BoutiqueImagePullFailure alert triggered Alertmanager.
Alertmanager called the internal FastAPI webhook.
The investigator selected Pod and Deployment tools and identified
the failed replacement image while recognising retained availability.

The webhook returned HTTP 200 after the investigator process finished.

### Manual recovery

Set the payment image explicitly to the known working `v0.1.0` tag,
then verified successful rollout completion.

No automated rollback was implemented.

## Repository layout

- infra/eks/: Terraform configuration and provider lock file
- monitoring/: Helm values, Prometheus rules and alert routing
- agent/: Collector, model integration, webhook and container build
- agent/k8s/: Agent Deployment, Service and RBAC
- docs/: Incident notes and captured demonstration results

The application fork is maintained separately:

https://github.com/shivangi-kapoor/microservices-demo

Its local checkout under apps/ is excluded from the parent repository.

## Deployment outline

This is an outline, not a one-command installer.

1. Configure an authorised AWS identity.
2. Review Terraform inputs, current public IP and expected costs.
3. Provision the EKS infrastructure.
4. Build and publish application images to ECR.
5. Configure the application overlay with the correct image addresses.
6. Deploy the application and verify checkout.
7. Install monitoring and apply custom alert rules.
8. Configure eligible Gemini API access.
9. Build and publish the agent image.
10. Create the Gemini Kubernetes Secret without committing its value.
11. Apply agent RBAC, Deployment and Service manifests.
12. Configure Alertmanager routing.
13. Run a controlled incident test and verify manual recovery.

The lab used Kubernetes 1.36, two t3.medium worker nodes and
kube-prometheus-stack chart 96.10.0. Recheck version support,
image availability and current pricing before recreating it.

Existing manifests include account-specific ECR addresses.
Update these for a different AWS account.

## Security and cost decisions

- Public EKS API access restricted to the operator's IPv4 /32.
- Internal ClusterIP access for the agent webhook.
- No public application load balancer.
- Kubernetes read access limited to Pods, Events and Deployments
  in the boutique namespace.
- No agent permission to read Kubernetes Secrets or modify workloads.
- Gemini key supplied through a Kubernetes Secret.
- No credentials stored in source code or container images.
- Temporary monitoring storage to reduce initial setup requirements.
- AWS infrastructure removed after testing.

Public worker subnets were a lab cost tradeoff to avoid a NAT gateway.
They are not presented as a production network recommendation.

Gemini free-tier availability depends on account eligibility and quotas.
Review provider data-use terms before sending evidence.

## Known limitations

- The webhook runs investigations synchronously.
- No durable queue or persistent duplicate-alert tracking.
- HTTP 200 confirms process completion, not validated diagnosis quality.
- Investigation results are written to container logs.
- Webhook authentication and network policies are not implemented.
- Automated remediation and CI/CD are not implemented.
- Initial webhook routing focuses on payment image-pull failures.
- Replica readiness does not prove end-to-end application functionality.
- Model statements must be checked against the supplied evidence.
- Evidence is collected through separate API calls, not an atomic snapshot.
- Pod logs and Prometheus queries are not yet agent tools.
- Monitoring history is ephemeral.

## Cleanup and recreation

The deployed EKS resources and project ECR repositories were deleted.
The remaining Terraform data-source entry is not a running resource.

Local Terraform state is private and must not be committed.

The Terraform configuration still describes the infrastructure.
Running a normal terraform apply will propose recreating it and
incurring new charges.

## Attribution

Online Boutique application source and original manifests:
GoogleCloudPlatform/microservices-demo.

Original copyright and licence notices are retained.
The custom work covers AWS infrastructure, deployment overlays,
monitoring configuration and the investigation agent.
