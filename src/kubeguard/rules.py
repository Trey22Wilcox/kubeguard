from .models import Finding


def check_single_replica(file, doc):
    if doc.get("kind") != "Deployment":
        return []
    replicas = doc.get("spec", {}).get("replicas", 1)
    if replicas < 2:
        return [
            Finding(
                rule_id="REL001",
                severity="medium",
                resource=doc.get("metadata", {}).get("name", "unknown"),
                file=file,
                message="Deployment runs a single replica; a pod restart or node drain causes downtime",
            )
        ]
    return []

def check_readiness_probe(file, doc):
    if doc.get("kind") != "Deployment":
        return []
    containers = (
        doc.get("spec", {})
        .get("template", {})
        .get("spec", {})
        .get("containers", [])
    )
    findings = []
    for container in containers:
        if "readinessProbe" not in container:
            findings.append(
                Finding(
                    rule_id="REL002",
                    severity="medium",
                    resource=doc.get("metadata", {}).get("name", "unknown"),
                    file=file,
                    message=f"Container '{container.get('name', 'unknown')}' has no readiness probe. "
                    "If it receives traffic, add one; if it's a worker or sidecar, this can be ignored.",
                )
            )
    return findings

def check_resource_limits(file, doc):
    if doc.get("kind") != "Deployment":
        return []
    containers = (
        doc.get("spec", {})
        .get("template", {})
        .get("spec", {})
        .get("containers", [])
    )
    findings = []
    for container in containers:
        limits = (container.get("resources") or {}).get("limits") or {}
        missing = [r for r in ("cpu", "memory") if r not in limits]
        if missing:
            findings.append(
                Finding(
                    rule_id="REL003",
                    severity="medium",
                    resource=doc.get("metadata", {}).get("name", "unknown"),
                    file=file,
                    message=f"Container '{container.get('name', 'unknown')}' has no {' or '.join(missing)} limit; "
                            "one container can starve others on the node",
                )
            )
    return findings

ALL_RULES = [check_single_replica, check_readiness_probe, check_resource_limits]