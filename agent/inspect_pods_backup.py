from kubernetes import client, config

# Use the same local cluster configuration as kubectl.
config.load_kube_config()

# Client for Kubernetes resources such as Pods and Events.
api = client.CoreV1Api()

# Read Pods only from our application namespace.
def collect_pods():
    """Return current Pod and container status."""
    pods = api.list_namespaced_pod(
        namespace="boutique",
        _request_timeout=20,
    )

    results = []

    for pod in pods.items:
        containers = []

        for container in pod.status.container_statuses or []:
            waiting = container.state.waiting

            containers.append({
                "name": container.name,
                "ready": container.ready,
                "restarts": container.restart_count,
                "waiting_reason": waiting.reason if waiting else None,
            })

        results.append({
            "name": pod.metadata.name,
            "phase": pod.status.phase,
            "containers": containers,
        })

    return results

def main():
    print("--- Current Pod status ---")

    pod_evidence = collect_pods()

    for pod in pod_evidence:
        print(f"\n{pod}")

    print("\n--- Historical warning events ---")

    events = api.list_namespaced_event(
        namespace="boutique",
        field_selector="type=Warning",
        _request_timeout=20,
    )

    events = sorted(
        events.items,
        key=lambda event: (
            event.last_timestamp
            or event.event_time
            or event.metadata.creation_timestamp
        ),
        reverse=True,
    )

    if not events:
        print("No warning events found.")

    for event in events[:10]:
        timestamp = (
            event.last_timestamp
            or event.event_time
            or event.metadata.creation_timestamp
        )

        print(f"\nLast recorded: {timestamp}")
        print(f"Resource: {event.involved_object.name}")
        print(f"Reason: {event.reason}")
        print(f"Message: {event.message}")


if __name__ == "__main__":
    main()
