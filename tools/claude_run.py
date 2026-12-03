#!/usr/bin/env python3
"""Run one headless `claude -p` step with the safety defaults always on, and log its cost.

Usage:
  claude_run.py --name STEP --log-dir DIR [--budget USD] [--allowed-tools LIST]
                [--permission-mode MODE] [--allow-log-in-repo] PROMPT [-- EXTRA CLAUDE ARGS...]
  claude_run.py --summary DIR

Every run gets, whatever the caller remembers:
  --max-budget-usd   from --budget, else $CLAUDE_RUN_BUDGET_USD, else 5
  --permission-mode  dontAsk unless given: anything outside --allowed-tools is denied
  --output-format json, and stdin from /dev/null (claude -p otherwise waits for stdin)

Writes DIR/STEP.json (raw output), DIR/STEP.md (the final answer) and appends one line to
DIR/cost-ledger.jsonl. `--summary DIR` totals that ledger.

The log directory must be outside the current git work tree, because a later `git add -A`
would commit the logs. Pass --allow-log-in-repo to override (for example if it is ignored).

Exit: 0 = success, 1 = claude ran but did not succeed (error, budget hit, max turns),
2 = bad usage or the run could not start. Set CLAUDE_BIN to use another claude binary.
Standard library only.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_BUDGET_USD = 5.0
LEDGER = "cost-ledger.jsonl"


def git_toplevel(path):
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=path,
                             capture_output=True, text=True, check=True)
        return Path(out.stdout.strip()).resolve()
    except (OSError, subprocess.CalledProcessError):
        return None


def inside(child, parent):
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def summary(log_dir):
    ledger = Path(log_dir) / LEDGER
    if not ledger.exists():
        print(f"no ledger at {ledger}")
        return 2
    rows = [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()]
    total = sum(r.get("total_cost_usd") or 0 for r in rows)
    failed = [r for r in rows if not r.get("ok")]
    print(f"{'step':<28} {'result':<24} {'cost':>8} {'budget':>8}")
    for r in rows:
        print(f"{r['name']:<28} {str(r.get('subtype')):<24} "
              f"${(r.get('total_cost_usd') or 0):>7.2f} ${r.get('budget_usd', 0):>7.2f}")
    print(f"runs={len(rows)} failed={len(failed)} total=${total:.2f}")
    return 0


def main(argv):
    if argv[:1] == ["--summary"]:
        return summary(argv[1]) if len(argv) == 2 else (print(__doc__) or 2)
    extra = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("prompt")
    ap.add_argument("--name", required=True)
    ap.add_argument("--log-dir", required=True)
    ap.add_argument("--budget", type=float)
    ap.add_argument("--allowed-tools", default="Read")
    ap.add_argument("--permission-mode", default="dontAsk")
    ap.add_argument("--allow-log-in-repo", action="store_true")
    try:
        opts = ap.parse_args(argv)
    except SystemExit:
        print(__doc__)
        return 2

    budget = opts.budget
    if budget is None:
        budget = float(os.environ.get("CLAUDE_RUN_BUDGET_USD", DEFAULT_BUDGET_USD))
    if budget <= 0:
        print("budget must be greater than 0")
        return 2
    for flag in ("--max-budget-usd", "--output-format", "--permission-mode"):
        if flag in extra:
            print(f"{flag} is set by claude_run.py; use its own option instead")
            return 2

    log_dir = Path(opts.log_dir).resolve()
    top = git_toplevel(Path.cwd())
    if top and inside(log_dir, top) and not opts.allow_log_in_repo:
        print(f"log dir {log_dir} is inside the git work tree {top}; a later `git add -A` "
              "would commit it. Use a directory outside the repo, or --allow-log-in-repo.")
        return 2
    log_dir.mkdir(parents=True, exist_ok=True)

    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", opts.prompt,
           "--permission-mode", opts.permission_mode,
           "--allowedTools", opts.allowed_tools,
           "--max-budget-usd", f"{budget:g}",
           "--output-format", "json", *extra]
    raw_path, md_path = log_dir / f"{opts.name}.json", log_dir / f"{opts.name}.md"
    started = datetime.datetime.now(datetime.timezone.utc)
    try:
        with open(raw_path, "w") as out, open(log_dir / f"{opts.name}.err", "w") as err:
            proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
    except OSError as e:
        print(f"could not start claude: {e}")
        return 2

    try:
        data = json.loads(raw_path.read_text() or "{}")
    except json.JSONDecodeError:
        data = {}
    ok = proc.returncode == 0 and data.get("subtype") == "success" and not data.get("is_error")
    md_path.write_text(data.get("result") or "")
    row = {
        "ts": started.isoformat(timespec="seconds"),
        "name": opts.name,
        "ok": ok,
        "exit_code": proc.returncode,
        "subtype": data.get("subtype", "no_json_output"),
        "total_cost_usd": data.get("total_cost_usd"),
        "budget_usd": budget,
        "num_turns": data.get("num_turns"),
        "duration_ms": data.get("duration_ms"),
        "session_id": data.get("session_id"),
    }
    with open(log_dir / LEDGER, "a") as f:
        f.write(json.dumps(row) + "\n")
    cost = row["total_cost_usd"]
    print(f"{opts.name}: {row['subtype']} cost="
          f"{'$%.2f' % cost if cost is not None else 'unknown'} budget=${budget:g}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
