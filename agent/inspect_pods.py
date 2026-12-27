import json
from datetime import datetime, timezone

from kubernetes import client, config

from cluster_auth import load_cluster_config

NAMESPACE = "boutique"


def collect_pods(api):
    """Collect current Pod and container status."""
    response = api.list_namespaced_pod(
        namespace=NAMESPACE,
        _request_timeout=20,
    )

    results = []

    for pod in response.items:
        containers = []

        for container in pod.status.container_statuses or []:
            state = container.state
            waiting = state.waiting if state else None
            terminated = state.terminated if state else None

            containers.append({
                "name": container.name,
                "image": container.image,
                "ready": container.ready,
                "restarts": container.restart_count,
                "waiting_reason": waiting.reason if waiting else None,
                "waiting_message": waiting.message if waiting else None,
                "terminated_reason": (
                    terminated.reason if terminated else None
                ),
            })

        results.append({
            "name": pod.metadata.name,
            "uid": pod.metadata.uid,
            "phase": pod.status.phase,
            "deleting": pod.metadata.deletion_timestamp is not None,
            "containers": containers,
        })

    return results


def event_timestamp(event):
    """Return the latest available occurrence timestamp."""
    series_time = (
        event.series.last_observed_time
        if event.series
        else None
    )

    return (
        series_time
        or event.last_timestamp
        or event.event_time
        or event.metadata.creation_timestamp
    )


def collect_events(api, pods):
    """Collect warning Events and identify references to current Pods."""
    response = api.list_namespaced_event(
        namespace=NAMESPACE,
        field_selector="type=Warning",
        _request_timeout=20,
    )

    events = sorted(
        response.items,
        key=event_timestamp,
        reverse=True,
    )

    current_pod_uids = {pod["uid"] for pod in pods}
    results = []

    for event in events[:10]:
        resource = event.involved_object
        timestamp = event_timestamp(event)

        results.append({
            "resource_name": resource.name,
            "resource_kind": resource.kind,
            "resource_uid": resource.uid,
            "matches_current_pod": (
                resource.uid in current_pod_uids
                if resource.kind == "Pod"
                else None
            ),
            "last_recorded": timestamp.isoformat(),
            "reason": event.reason,
            "message": event.message,
        })

    return results


def collect_deployments(api):
    """Collect Deployment availability and rollout information."""
    response = api.list_namespaced_deployment(
        namespace=NAMESPACE,
        _request_timeout=20,
    )

    results = []

    for deployment in response.items:
        results.append({
            "name": deployment.metadata.name,
            "desired_replicas": deployment.spec.replicas,
            "updated_replicas": (
                deployment.status.updated_replicas or 0
            ),
            "available_replicas": (
                deployment.status.available_replicas or 0
            ),
            "generation": deployment.metadata.generation,
            "observed_generation": (
                deployment.status.observed_generation
            ),
            "conditions": [
                {
                    "type": condition.type,
                    "status": condition.status,
                    "reason": condition.reason,
                    "message": condition.message,
                }
                for condition in deployment.status.conditions or []
            ],
        })

    return results


def collect_evidence():
    """Collect read-only evidence from the configured cluster."""
    load_cluster_config()

    core_api = client.CoreV1Api()
    apps_api = client.AppsV1Api()

    pods = collect_pods(core_api)
    events = collect_events(core_api, pods)
    deployments = collect_deployments(apps_api)

    return {
        "namespace": NAMESPACE,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "pods": pods,
        "warning_events": events,
        "deployments": deployments,
    }


def main():
    evidence = collect_evidence()
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
