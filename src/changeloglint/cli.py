"""CLI entrypoint for ChangelogLint."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from .linter import lint_changelog


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="changeloglint",
        description="Validate Keep-a-Changelog formatting, SemVer order, and release links.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    check_p = sub.add_parser("check", help="Lint a CHANGELOG.md file.")
    check_p.add_argument("path", nargs="?", default="CHANGELOG.md", help="Path to CHANGELOG.md.")
    check_p.add_argument("--strict", action="store_true", help="Fail on warnings.")
    check_p.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    report = lint_changelog(Path(args.path).resolve())
    has_warnings = any(f.severity == "warning" for f in report.findings)
    passed = report.passed and (not args.strict or not has_warnings)

    if args.format == "json":
        payload = {
            "path": report.path,
            "versions": report.versions,
            "has_unreleased": report.has_unreleased,
            "findings": [asdict(f) for f in report.findings],
            "passed": passed,
        }
        print(json.dumps(payload, indent=2))
    else:
        print(f"Changelog: {report.path} ({len(report.versions)} releases)")
        for f in report.findings:
            print(f"[{f.severity.upper()}] {f.rule_id} (line {f.line}): {f.message}")
        print(f"Result: {'PASS' if passed else 'FAIL'}")

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
