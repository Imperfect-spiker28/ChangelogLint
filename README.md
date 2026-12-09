# ChangelogLint

Zero-dependency Keep-a-Changelog validator, SemVer heading checker, and release-notes CI gate.

## Features
- **Section & Completeness Checks (`CL001`):** Ensures `# Changelog`, `## [Unreleased]`, and non-empty release sections.
- **SemVer & Date Validation (`CL002`):** Validates `## [X.Y.Z] - YYYY-MM-DD` headings, descending SemVer order, and duplicate releases.
- **Category & Link Checks (`CL003`):** Verifies standard categories (`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`) and comparison reference links.
- **JSON & Strict Modes:** Supports `--format json` and `--strict` for CI pipelines.

## Quick Start

```bash
pip install -e .
changeloglint check CHANGELOG.md --format text
changeloglint check CHANGELOG.md --strict --format json
```
