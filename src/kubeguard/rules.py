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