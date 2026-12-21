from src.kubeguard.loader import load_all
from src.kubeguard.rules import check_single_replica, check_readiness_probe, check_resource_limits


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

def test_readiness_probe_flags_missing_probe():
    findings = run_rule(check_readiness_probe, "tests/fixtures/bad-no-readiness-probe.yaml")
    assert len(findings) == 1
    assert findings[0].rule_id == "REL002"


def test_readiness_probe_passes_when_present():
    findings = run_rule(check_readiness_probe, "tests/fixtures/good-readiness-probe.yaml")
    assert findings == []

def test_single_replica_flags_missing_replicas_field():
    findings = run_rule(check_single_replica, "tests/fixtures/bad-missing-replica-field.yaml")
    assert len(findings) == 1
    assert findings[0].rule_id == "REL001"

def test_readiness_probe_flags_only_container_missing_probe():
    findings = run_rule(check_readiness_probe, "tests/fixtures/bad-two-containers-one-missing-probe.yaml")
    assert len(findings) == 1
    assert "worker" in findings[0].message

def test_rules_ignore_non_deployment_resources():
    assert run_rule(check_single_replica, "tests/fixtures/service-only.yaml") == []
    assert run_rule(check_readiness_probe, "tests/fixtures/service-only.yaml") == []

def test_resource_limits_flags_missing_limits():
    findings = run_rule(check_resource_limits, "tests/fixtures/bad-no-resource-limits.yaml")
    assert len(findings) == 1
    assert findings[0].rule_id == "REL003"


def test_resource_limits_passes_when_set():
    findings = run_rule(check_resource_limits, "tests/fixtures/good-resource-limits.yaml")
    assert findings == []