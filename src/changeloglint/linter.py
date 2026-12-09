"""Core Keep-a-Changelog parser, SemVer ordering validator, and CI gate."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re

RELEASE_HEADING_RE = re.compile(
    r"^##\s+\[(?P<version>[^\]]+)\](?:\s+-\s+(?P<date>\d{4}-\d{2}-\d{2}))?(?:\s+\[YANKED\])?$"
)
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$")
LINK_REF_RE = re.compile(r"^\[(?P<label>[^\]]+)\]:\s+https?://\S+$")
ALLOWED_CATEGORIES = {"Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"}


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    line: int
    message: str


@dataclass
class Report:
    path: str
    versions: list[str] = field(default_factory=list)
    has_unreleased: bool = False
    findings: list[Finding] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not any(f.severity == "error" for f in self.findings)


def _parse_semver(ver: str) -> tuple[int, int, int] | None:
    match = SEMVER_RE.match(ver)
    if not match:
        return None
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def lint_changelog(path: Path) -> Report:
    if not path.is_file():
        return Report(
            path=str(path),
            findings=[Finding("CL000", "error", 0, f"Changelog file not found: {path}")],
        )

    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    findings: list[Finding] = []
    versions: list[str] = []
    has_unreleased = False
    seen_versions: set[str] = set()
    link_refs: set[str] = set()
    prev_semver: tuple[int, int, int] | None = None
    in_section: str | None = None
    section_has_content = False

    has_h1 = any(line.startswith("# ") for line in lines)
    if not has_h1:
        findings.append(Finding("CL001", "warning", 1, "Missing top-level '# Changelog' heading."))

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        link_match = LINK_REF_RE.match(stripped)
        if link_match:
            link_refs.add(link_match.group("label"))
            continue

        if stripped.startswith("## "):
            if in_section is not None and in_section.lower() != "unreleased" and not section_has_content:
                findings.append(Finding("CL001", "error", idx - 1, f"Release section [{in_section}] has no entries."))

            h2_match = RELEASE_HEADING_RE.match(stripped)
            if not h2_match:
                findings.append(
                    Finding(
                        "CL002",
                        "error",
                        idx,
                        "Invalid release heading; expected '## [Unreleased]' or '## [X.Y.Z] - YYYY-MM-DD'.",
                    )
                )
                in_section = None
                section_has_content = False
                continue

            ver = h2_match.group("version")
            date_str = h2_match.group("date")
            in_section = ver
            section_has_content = False

            if ver.lower() == "unreleased":
                has_unreleased = True
                continue

            if not date_str:
                findings.append(Finding("CL002", "error", idx, f"Release [{ver}] is missing ISO date YYYY-MM-DD."))

            parsed = _parse_semver(ver)
            if parsed is None:
                findings.append(Finding("CL002", "error", idx, f"Version [{ver}] is not valid SemVer."))
            else:
                if ver in seen_versions:
                    findings.append(Finding("CL002", "error", idx, f"Duplicate version [{ver}]."))
                elif prev_semver is not None and parsed > prev_semver:
                    findings.append(
                        Finding(
                            "CL002",
                            "error",
                            idx,
                            f"Version [{ver}] is out of descending SemVer order.",
                        )
                    )
                prev_semver = parsed
                seen_versions.add(ver)
                versions.append(ver)
            continue

        if stripped.startswith("### "):
            cat = stripped[4:].strip()
            if cat not in ALLOWED_CATEGORIES:
                findings.append(
                    Finding(
                        "CL003",
                        "warning",
                        idx,
                        f"Non-standard Keep-a-Changelog category '{cat}'.",
                    )
                )
            section_has_content = True
            continue

        if stripped and in_section is not None and not stripped.startswith("<!--"):
            section_has_content = True

    if in_section is not None and in_section.lower() != "unreleased" and not section_has_content:
        findings.append(Finding("CL001", "error", len(lines), f"Release section [{in_section}] has no entries."))

    if not has_unreleased:
        findings.append(Finding("CL001", "warning", 1, "Missing '## [Unreleased]' section."))

    for ver in versions:
        if ver not in link_refs:
            findings.append(
                Finding(
                    "CL003",
                    "warning",
                    len(lines),
                    f"Missing comparison reference link '[{ver}]: https://...' at bottom of file.",
                )
            )

    return Report(
        path=str(path),
        versions=versions,
        has_unreleased=has_unreleased,
        findings=findings,
    )
