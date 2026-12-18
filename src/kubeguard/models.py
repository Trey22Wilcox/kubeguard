from dataclasses import dataclass


@dataclass
class Finding:
    rule_id: str
    severity: str
    resource: str
    file: str
    message: str