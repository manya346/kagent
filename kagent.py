from kubernetes import client, config
import time

config.load_incluster_config()
v1 = client.CoreV1Api()

def monitor():
    nodes = v1.list_node()

    for node in nodes.items:
        node_name = node.metadata.name
        print(f"\n--- Monitoring Node: {node_name} ---")

        pods = v1.list_pod_for_all_namespaces(
            field_selector=f"spec.nodeName={node_name}"
        )

        print(f"Pod Count: {len(pods.items)}")

        for pod in pods.items:
            check_security(pod)

def check_security(pod):
    for container in pod.spec.containers:
        sc = container.security_context

        # Privileged container
        if sc and sc.privileged:
            print(f"[ALERT] Privileged container in pod {pod.metadata.name}")

        # Root execution
        if sc and sc.run_as_user == 0:
            print(f"[ALERT] Root execution in pod {pod.metadata.name}")

        # Untrusted image
        if not container.image.startswith("registry.k8s.io"):
            print(f"[WARNING] Untrusted image: {container.image}")

        # CrashLoopBackOff
        if pod.status.container_statuses:
            for status in pod.status.container_statuses:
                if status.restart_count and status.restart_count > 2:
                    print(f"[ALERT] Pod {pod.metadata.name} restarting frequently (Crash suspected)")

while True:
    monitor()
    time.sleep(30)
