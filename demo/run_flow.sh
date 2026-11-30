#!/usr/bin/env bash
# Run the whole SDLC flow headlessly on the demo for PAY-102, one stage per step.
#
# Usage: demo/run_flow.sh <workdir> [from-step] [to-step]
#   <workdir> must have been created with demo/setup.sh.
#   Steps: 1 intent · 2 gate · 3 spec · 4 test design · 5 plan · 6 implement · 7 verify
#          8 PR review · 9 pipeline failure + triage · 10 defect draft
#   Per-step results (JSON + Markdown) go to <workdir>.flow-log/ (or $FLOW_LOG_DIR).
#
# HUMAN DECISIONS ARE SIMULATED. Where a person would accept the intent, the spec or the
# plan, this script stamps "(SIMULATED for demo)" in the status line and commits. In real
# use, a PO or engineer reviews and accepts each artifact.
set -euo pipefail
WORK="$(cd "${1:?usage: run_flow.sh <workdir> [from] [to]}" && pwd)"
FROM="${2:-1}"; TO="${3:-10}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
ID=PAY-102
LOG="${FLOW_LOG_DIR:-$WORK.flow-log}"; mkdir -p "$LOG"   # outside the repo, so git add -A never commits it
cd "$WORK"
git config user.name demo; git config user.email demo@example.com

claude_run() {  # claude_run <step-name> <allowed-tools> <prompt> [extra args...]
  local name="$1" tools="$2" prompt="$3"; shift 3
  echo "── step: $name"
  claude -p "$prompt" --plugin-dir "$REPO/dev-workflow" --plugin-dir "$REPO/qe-workflow" \
    --permission-mode dontAsk --allowedTools "$tools" --max-budget-usd 5 \
    --output-format json "$@" < /dev/null > "$LOG/$name.json" 2> "$LOG/$name.err" || true
  python3 - "$LOG/$name.json" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
    print(f"   {d.get('subtype')}  cost=${d.get('total_cost_usd', 0):.2f}")
    open(sys.argv[1].replace('.json', '.md'), 'w').write(d.get('result', ''))
except Exception as e:
    print(f"   could not read result: {e}")
PY
}
simulate_accept() {  # simulate_accept <file> <role>
  sed -i -E "s/Status: [^·]*/Status: accepted (by $2, SIMULATED for demo, $(date +%F)) /" "$1"
  git add -A; git commit -qm "$ID: $2 accepts $(basename "$1") (SIMULATED for demo)"
  echo "   SIMULATED HUMAN DECISION: $2 accepted $1"
}
step() { [ "$1" -ge "$FROM" ] && [ "$1" -le "$TO" ]; }
READ="Skill,Read,Glob,Grep"

if step 1; then
  cp "$REPO/demo/brief-$ID.md" brief.md
  claude_run 1-intent "$READ,Write,Edit,Bash(python3:*)" \
    "Use the intent-capture skill for $ID. The originator isn't available for questions in this run: treat ./brief.md as their answers, and put anything it doesn't answer under Open questions. Write sdlc/$ID/intent.md. Don't commit."
  python3 "$REPO/dev-workflow/scripts/check_sdlc.py" intent "sdlc/$ID/intent.md" || true
fi
if step 2; then
  claude_run 2-gate "$READ,Write,Bash(python3:*)" \
    "Gate the story in sdlc/$ID/intent.md (story ID $ID, quality gate only). Write artifacts under ./qe-artifacts/." \
    --agent qe-workflow:story-gatekeeper
  python3 "$REPO/qe-workflow/skills/us-quality-gate/scripts/score_gate.py" "qe-artifacts/$ID/01-quality-report.json" || true
  simulate_accept "sdlc/$ID/intent.md" "PO"
fi
if step 3; then
  claude_run 3-spec "$READ,Write,Edit,Bash(python3:*)" \
    "Use the spec-design skill to write sdlc/$ID/spec.md from sdlc/$ID/intent.md. Apply every policy skill available. Do not edit any other file."
  python3 "$REPO/dev-workflow/scripts/check_sdlc.py" spec "sdlc/$ID/spec.md" --intent "sdlc/$ID/intent.md" || true
  simulate_accept "sdlc/$ID/spec.md" "PO"
fi
if step 4; then
  claude_run 4-test-design "$READ,Write,Edit,Bash(python3:*)" \
    "Use the qe-workflow:test-case-generation skill for story $ID, starting from sdlc/$ID/spec.md. Write qe-artifacts/$ID/03-test-cases.json and validate it. Don't push anything to external tools."
  python3 "$REPO/qe-workflow/shared/scripts/validate.py" test-cases "qe-artifacts/$ID/03-test-cases.json" || true
  git add -A; git commit -qm "$ID: test design" || true
fi
if step 5; then
  claude_run 5-plan "$READ,Write,Edit,Bash(python3:*)" \
    "Use the implementation-plan skill for $ID: write sdlc/$ID/plan.md from sdlc/$ID/spec.md and qe-artifacts/$ID/03-test-cases.json, and make the traceability check pass. Leave Status as draft. Don't edit code."
  python3 "$REPO/dev-workflow/scripts/check_sdlc.py" plan "sdlc/$ID/plan.md" --test-cases "qe-artifacts/$ID/03-test-cases.json" --spec "sdlc/$ID/spec.md" || true
  simulate_accept "sdlc/$ID/plan.md" "engineer"
fi
if step 6; then
  git switch -q -c "feature/$ID" 2>/dev/null || git switch -q "feature/$ID"
  claude_run 6-implement "$READ,Write,Edit,Bash(python3:*),Bash(git status:*),Bash(git diff:*)" \
    "Use the implement-with-tests skill to implement the accepted plan sdlc/$ID/plan.md (feature mode). Write the tests for the TC IDs the plan says this change adds. Run the Proof until it's green and paste the output. Don't commit."
  python3 -m pytest -q | tail -3 || true
  git add -A; git commit -qm "$ID: free standard shipping over \$50" || true
fi
if step 7; then
  claude_run 7-verify "Read,Grep,Glob,Bash(python3 -m pytest:*),Bash(git diff:*)" \
    "Verify sdlc/$ID/plan.md against the change on this branch (base branch: main)." \
    --agent dev-workflow:test-verifier
fi
if step 8; then
  claude_run 8-review "$READ,Bash(git diff:*),Bash(git log:*),Bash(git show:*)" \
    "Review the change main...feature/$ID (branch feature/$ID). Use REVIEW.md at the repo root, and sdlc/$ID/spec.md, plan.md and qe-artifacts/$ID/03-test-cases.json. Return only the review in Markdown, ending with the REVIEW-TALLY line." \
    --agent dev-workflow:pr-reviewer
  grep -Eo 'REVIEW-TALLY: [^`]*' "$LOG/8-review.md" | tail -1 || true
fi
if step 9; then
  # Simulate a later, unrelated "refactor" that introduces a real product bug.
  sed -i 's/ROUND_HALF_UP/ROUND_HALF_EVEN/g' src/checkout/promo.py
  git commit -qam "refactor: tidy promo rounding (introduces a bug, for the demo)"
  mkdir -p test-results
  python3 -m pytest -q --junitxml=test-results/junit.xml > test-results/pytest.log 2>&1 || true
  tail -2 test-results/pytest.log
  claude_run 9-triage "$READ,Write,Bash(python3:*),Bash(git log:*)" \
    "Triage test run demo-1 (build: $(git rev-parse --short HEAD)). Reports are in ./test-results/. The tested source is in the current directory, and recent commits can be read with git log. Write the triage file to ./qe-artifacts/runs/demo-1/06-triage-demo-1.json." \
    --agent qe-workflow:triage-analyst
  python3 "$REPO/qe-workflow/shared/scripts/triage_summary.py" qe-artifacts/runs/demo-1/06-triage-demo-1.json || true
fi
if step 10; then
  claude_run 10-defect "$READ,Write,Bash(python3:*),Bash(git log:*),Bash(git show:*)" \
    "Use the qe-workflow:defect-raising skill for the failures routed to defect-raising in qe-artifacts/runs/demo-1/06-triage-demo-1.json. There is no tracker connected, so skip the duplicate search and say so. Write qe-artifacts/PAY-101/08-defects.json with status draft. Don't create anything externally."
  python3 "$REPO/qe-workflow/shared/scripts/validate.py" defect qe-artifacts/PAY-101/08-defects.json || true
fi
echo "Done. Outputs: sdlc/$ID/, qe-artifacts/, and per-step results in $LOG/"
