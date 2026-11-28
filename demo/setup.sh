#!/usr/bin/env bash
# Create a fresh, standalone working copy of the demo with the plugins' edit-guard hook.
# Usage: demo/setup.sh <target-dir>
# Then: cd <target-dir> && claude --plugin-dir <repo>/dev-workflow --plugin-dir <repo>/qe-workflow
set -euo pipefail
TARGET="${1:?usage: demo/setup.sh <target-dir>}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
[ -e "$TARGET" ] && { echo "$TARGET already exists"; exit 1; }
cp -r "$REPO/demo/shop-checkout" "$TARGET"
cd "$TARGET"
cat > .claude/settings.json <<JSON
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Edit|MultiEdit|Write",
        "hooks": [ { "type": "command", "command": "python3 $REPO/dev-workflow/hooks/guard_edits.py" } ] }
    ]
  }
}
JSON
printf 'test-results/\n__pycache__/\n.pytest_cache/\n.claude/fix-mode\n' > .gitignore
git init -q -b main
git add -A
git -c user.name=demo -c user.email=demo@example.com commit -qm "shop-checkout demo: initial state"
echo "Demo ready in $TARGET"
echo "Start: cd $TARGET && claude --plugin-dir $REPO/dev-workflow --plugin-dir $REPO/qe-workflow"
