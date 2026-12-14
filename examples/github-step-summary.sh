#!/usr/bin/env bash
echo '### ChangelogLint Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
