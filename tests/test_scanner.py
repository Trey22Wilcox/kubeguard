import pytest

from src.kubeguard.loader import load_all
from src.kubeguard.scanner import scan


def test_scan_reports_unparseable_yaml_as_finding():
    findings = scan("tests/broken")
    assert [f.rule_id for f in findings] == ["PARSE001"]


def test_scan_runs_all_rules_on_a_bad_manifest():
    findings = scan("tests/fixtures/bad-single-replica.yaml")
    assert "REL001" in [f.rule_id for f in findings]


def test_missing_path_raises_error():
    with pytest.raises(FileNotFoundError):
        load_all("tests/fixtures/does-not-exist.yaml")