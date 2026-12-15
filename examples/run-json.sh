#!/usr/bin/env bash
set -euo pipefail
echo 'Running ChangelogLint checks'
pytest -q
