"""Zero-dependency Keep-a-Changelog validator and SemVer release-notes linter."""

from .linter import Finding, Report, lint_changelog

__all__ = ["Finding", "Report", "lint_changelog"]
__version__ = "0.1.0"
