from pathlib import Path

from changeloglint.linter import lint_changelog


def test_valid_keep_a_changelog(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(
        "# Changelog\n\n"
        "## [Unreleased]\n\n"
        "## [1.1.0] - 2026-12-08\n"
        "### Added\n"
        "- JSON output mode.\n\n"
        "## [1.0.0] - 2026-12-01\n"
        "### Added\n"
        "- Initial release.\n\n"
        "[1.1.0]: https://github.com/example/repo/compare/v1.0.0...v1.1.0\n"
        "[1.0.0]: https://github.com/example/repo/releases/tag/v1.0.0\n",
        encoding="utf-8",
    )

    report = lint_changelog(changelog)
    assert report.passed
    assert report.has_unreleased
    assert report.versions == ["1.1.0", "1.0.0"]
    assert report.findings == []


def test_flags_invalid_semver_order_empty_section_and_bad_category(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(
        "# Changelog\n\n"
        "## [1.0.0] - 2026-12-01\n\n"
        "## [2.0.0] - 2026-12-05\n"
        "### Miscellaneous\n"
        "- Breaking change.\n",
        encoding="utf-8",
    )

    report = lint_changelog(changelog)
    rule_ids = {f.rule_id for f in report.findings}
    assert not report.passed
    assert "CL001" in rule_ids
    assert "CL002" in rule_ids
    assert "CL003" in rule_ids
