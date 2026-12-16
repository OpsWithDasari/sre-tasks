from mcp.server.fastmcp import FastMCP
from kubernetes import client, config
from kubernetes.client.exceptions import ApiException

# Connect using the current Kubernetes context.
# This uses the identity configured in kubeconfig.
config.load_kube_config()

v1 = client.CoreV1Api()

# MCP server
mcp = FastMCP("kubernetes-sre-agent")

# Restrict investigation to approved namespaces.
ALLOWED_NAMESPACES = {"sre-lab"}

def validate_namespace(namespace):
    if namespace not in ALLOWED_NAMESPACES:
        raise ValueError("Namespace is not allowed")

# Tool 1: Find CrashLoopBackOff pods
@mcp.tool()
def list_crashloop_pods(namespace: str = "sre-lab") -> list:

    validate_namespace(namespace)

    pods = v1.list_namespaced_pod(namespace=namespace)

    result = []

    for pod in pods.items:

        statuses = pod.status.container_statuses or []

        for container in statuses:

            if container.state.waiting and \
               container.state.waiting.reason == "CrashLoopBackOff":

                result.append({
                    "pod": pod.metadata.name,
                    "container": container.name,
                    "namespace": namespace,
                    "restart_count": container.restart_count,
                    "reason": "CrashLoopBackOff"
                })

    return result


# Tool 2: Get pod diagnostics
@mcp.tool()
def get_pod_diagnostics(
    pod_name: str,
    namespace: str = "sre-lab"
) -> dict:

    validate_namespace(namespace)

    pod = v1.read_namespaced_pod(
        name=pod_name,
        namespace=namespace
    )

    result = {
        "pod": pod_name,
        "namespace": namespace,
        "phase": pod.status.phase,
        "node": pod.spec.node_name,
        "containers": []
    }

    statuses = pod.status.container_statuses or []

    for container in statuses:

        state = container.state
        last_state = container.last_state

        current_reason = None
        current_message = None

        if state.waiting:
            current_reason = state.waiting.reason
            current_message = state.waiting.message

        elif state.terminated:
            current_reason = state.terminated.reason
            current_message = state.terminated.message

        previous_termination = None

        if last_state.terminated:
            previous_termination = {
                "reason": last_state.terminated.reason,
                "exit_code": last_state.terminated.exit_code,
                "message": last_state.terminated.message
            }

        result["containers"].append({
            "name": container.name,
            "ready": container.ready,
            "restart_count": container.restart_count,
            "current_reason": current_reason,
            "current_message": current_message,
            "last_termination": previous_termination
        })

    return result


# Tool 3: Get previous container logs
@mcp.tool()
def get_previous_logs(
    pod_name: str,
    container_name: str,
    namespace: str = "sre-lab"
) -> str:

    validate_namespace(namespace)

    # Validate that the container belongs to this pod.
    pod = v1.read_namespaced_pod(
        name=pod_name,
        namespace=namespace
    )

    container_names = {
        container.name for container in pod.spec.containers
    }

    if container_name not in container_names:
        raise ValueError("Container does not belong to this pod")

    try:
        logs = v1.read_namespaced_pod_log(
            name=pod_name,
            namespace=namespace,
            container=container_name,
            previous=True,
            tail_lines=100
        )

        return logs

    except ApiException as error:
        return f"Unable to retrieve previous logs: {error.reason}"


# Tool 4: Get Kubernetes events
@mcp.tool()
def get_pod_events(
    pod_name: str,
    namespace: str = "sre-lab"
) -> list:

    validate_namespace(namespace)

    events = v1.list_namespaced_event(
        namespace=namespace,
        field_selector=f"involvedObject.name={pod_name}"
    )

    result = []

    for event in events.items:

        result.append({
            "reason": event.reason,
            "message": event.message,
            "type": event.type,
            "count": event.count,
            "last_timestamp": str(
                event.last_timestamp or event.event_time
            )
        })

    return result


if __name__ == "__main__":
    mcp.run(transport="stdio")