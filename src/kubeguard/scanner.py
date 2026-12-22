from .loader import load_all
from .models import Finding
from .rules import ALL_RULES


def scan(path):
    docs, errors = load_all(path)
    findings = []
    for file, message in errors:
        findings.append(
            Finding("PARSE001", "high", "-", file,
                    f"Could not parse YAML: {message.splitlines()[0]}")
        )
    for file, doc in docs:
        if not isinstance(doc, dict):
            continue
        for rule in ALL_RULES:
            findings.extend(rule(file, doc))
    return findings