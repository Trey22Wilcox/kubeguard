import argparse
import json
import sys
from dataclasses import asdict

from .scanner import scan

SEVERITY_ORDER = {"low": 1, "medium": 2, "high": 3}


def format_text(findings):
    lines = []
    for f in sorted(findings, key=lambda f: (f.file, f.rule_id)):
        lines.append(
            f"{f.severity.upper():6} {f.rule_id}  {f.file}  [{f.resource}]  {f.message}"
        )
    lines.append(f"\n{len(findings)} finding(s)")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kubeguard")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="scan manifests for policy violations")
    check.add_argument("path")
    check.add_argument("--format", choices=["text", "json"], default="text")
    check.add_argument("--fail-on", choices=list(SEVERITY_ORDER), default="medium")
    args = parser.parse_args(argv)

    try:
        findings = scan(args.path)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        print(format_text(findings))

    threshold = SEVERITY_ORDER[args.fail_on]
    failing = [f for f in findings if SEVERITY_ORDER[f.severity] >= threshold]
    return 1 if failing else 0


if __name__ == "__main__":
    sys.exit(main())