from src.kubeguard.loader import load_all
from src.kubeguard.rules import check_single_replica


def run_rule(rule, path):
    docs, errors = load_all(path)
    assert not errors, f"YAML parsing errors: {errors}"
    findings = []
    for file, doc in docs:
        findings.extend(rule(file, doc))
    return findings


def test_single_replica_flags_bad_manifest():
    findings = run_rule(check_single_replica, "tests/fixtures/bad-single-replica.yaml")
    assert len(findings) == 1
    assert findings[0].rule_id == "REL001"
    assert findings[0].resource == "web"


def test_single_replica_passes_good_manifest():
    findings = run_rule(check_single_replica, "tests/fixtures/good-two-replicas.yaml")
    assert findings == []