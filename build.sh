#!/usr/bin/env bash
# Runs the tests, validates the skill and plugin, and builds dist/ai-coach.zip
# (Claude app skill upload) and dist/ai-coach-plugin.zip (whole folder, for Claude Code).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
SKILL="$ROOT/plugins/ai-coach/skills/ai-coach"
python3 -m unittest discover -s "$ROOT/tests"
find "$ROOT" -name __pycache__ -type d -prune -exec rm -rf {} +
mkdir -p "$ROOT/dist"
rm -f "$ROOT/dist/ai-coach.zip" "$ROOT/dist/ai-coach-plugin.zip"
(cd "$ROOT/plugins/ai-coach/skills" && zip -qr "$ROOT/dist/ai-coach.zip" ai-coach -x '*/__pycache__/*' '*.pyc' '*/.DS_Store')
(cd "$ROOT/.." && zip -qr "$ROOT/dist/ai-coach-plugin.zip" "$(basename "$ROOT")" -x '*/dist/*' '*/__pycache__/*' '*.pyc' '*/.DS_Store' '*-workspace/*')
if command -v claude >/dev/null 2>&1; then claude plugin validate "$ROOT" && claude plugin validate "$ROOT/plugins/ai-coach"; fi
echo "Built: $ROOT/dist/ai-coach.zip and $ROOT/dist/ai-coach-plugin.zip"
