import json

from src.kubeguard.cli import main


def test_cli_exits_1_when_findings_meet_threshold():
    assert main(["check", "tests/fixtures/bad-single-replica.yaml"]) == 1


def test_cli_exits_0_when_findings_are_below_threshold():
    assert main(["check", "tests/fixtures/bad-single-replica.yaml", "--fail-on", "high"]) == 0


def test_cli_exits_0_on_fully_compliant_manifest():
    assert main(["check", "tests/fixtures/good-all-rules.yaml"]) == 0


def test_cli_exits_2_on_missing_path():
    assert main(["check", "tests/fixtures/does-not-exist"]) == 2


def test_cli_outputs_valid_json(capsys):
    exit_code = main([
        "check",
        "tests/fixtures/bad-single-replica.yaml",
        "--format",
        "json",
    ])

    captured = capsys.readouterr()
    findings = json.loads(captured.out)

    assert exit_code == 1
    assert "REL001" in [f["rule_id"] for f in findings]
    assert set(findings[0]) == {"rule_id", "severity", "resource", "file", "message"}