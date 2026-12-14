# ChangelogLint Architecture

## Source Modules

- `src/changeloglint/__init__.py`
- `src/changeloglint/cli.py`
- `src/changeloglint/linter.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
