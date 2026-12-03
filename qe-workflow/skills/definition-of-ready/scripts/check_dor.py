#!/usr/bin/env python3
"""Compute the Definition of Ready decision.

Usage: check_dor.py <dor-result.json> [--team NAME] [--write] [--fix-plan PATH]

Any required condition with status other than 'met' blocks. 'unknown' blocks too:
if nobody can show it is met, it is not met. Exit 0 = ready, 1 = blocked, 2 = invalid.

--team NAME      Use the checklist registered for NAME in gates.json
                 (definition_of_ready.teams). Without it, the result's own "team" field
                 is used, then the QE_TEAM environment variable, then the default checklist.
--write          Write decision, blocking, team and decided_by back into the result file.
--fix-plan PATH  Write a fix plan (shared/schemas/dor-fix-plan.schema.json): one proposed
                 action per condition that is not met. The script only proposes; the skill
                 shows the plan and applies it only after the user confirms.
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared" / "scripts"))
from qe_common import gates_config, load_json, plugin_file, validate, write_json  # noqa: E402

DEFAULT_TEAM = "default"


def resolve_checklist(cfg, team):
    """Return (team, checklist path). Raises ValueError for an unknown team."""
    teams = cfg.get("teams", {})
    if team in (None, "", DEFAULT_TEAM):
        return DEFAULT_TEAM, cfg["checklist_file"]
    if team not in teams:
        known = ", ".join(sorted([DEFAULT_TEAM, *teams])) or DEFAULT_TEAM
        raise ValueError(f"unknown team '{team}' (known: {known})")
    return team, teams[team]


def fix_action(cond, given, severity):
    """One proposed action for a condition that is not met. Deterministic text."""
    status = given["status"]
    fix = cond.get("fix", {})
    owner = given.get("owner") or fix.get("owner") or "unassigned"
    if status == "unknown":
        action = "ask_user"
        text = fix.get("question") or (
            f"Who can confirm '{cond['id']}'? Needed: {cond['description']}")
    else:
        action = fix.get("action", "comment")
        text = fix.get("hint") or f"Action needed ({owner}): {cond['description']}"
    return {
        "condition": cond["id"],
        "status": status,
        "severity": severity,
        "owner": owner,
        "action": action,
        "text": text,
        "evidence_so_far": given.get("evidence", ""),
    }


def build_fix_plan(result, team, checklist, given, decision, cfg):
    actions = []
    for cond in checklist["conditions"]:
        g = given[cond["id"]]
        if g["status"] in ("met", "not_applicable"):
            continue
        actions.append(fix_action(cond, g, "blocker" if cond["required"] else "warning"))
    label = cfg.get("blocked_label")
    if decision == "blocked" and label:
        actions.append({"condition": "*", "status": "blocked", "severity": "blocker",
                        "owner": "QE", "action": "add_label", "text": label,
                        "evidence_so_far": ""})
    actions = [{"id": f"F{i}", **a} for i, a in enumerate(actions, 1)]
    return {
        "story_id": result.get("story_id", ""),
        "team": team,
        "decision": decision,
        "actions": actions,
        "apply_rule": ("Show every action, then ask once: yes / edit / cancel. Apply only on "
                       "yes. Never mark a condition met as a fix; re-run the check after "
                       "the owners act."),
    }


def main(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("result")
    ap.add_argument("--team")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--fix-plan")
    try:
        opts = ap.parse_args(argv)
    except SystemExit:
        print(__doc__)
        return 2

    result = load_json(opts.result)
    errors = validate(result, load_json(plugin_file("shared/schemas/dor-result.schema.json")))
    cfg = gates_config()["definition_of_ready"]
    wanted = opts.team or result.get("team") or os.environ.get("QE_TEAM")
    try:
        team, checklist_file = resolve_checklist(cfg, wanted)
    except ValueError as e:
        print(f"INVALID INPUT:\n  - {e}")
        return 2
    if opts.team and result.get("team") and result["team"] != opts.team:
        errors.append(f"--team {opts.team} differs from the result's team '{result['team']}'")
    checklist = load_json(plugin_file(checklist_file))
    given = {c["id"]: c for c in result.get("conditions", [])}
    for cond in checklist["conditions"]:
        if cond["id"] not in given:
            errors.append(f"condition '{cond['id']}' not assessed")
    if errors:
        print("INVALID INPUT:\n  - " + "\n  - ".join(errors))
        return 2

    print(f"team={team} checklist={checklist_file}")
    blocking = []
    for cond in checklist["conditions"]:
        status = given[cond["id"]]["status"]
        if cond["required"] and status != "met":
            blocking.append(f"{cond['id']}: {status}")
        elif not cond["required"] and status in ("not_met", "unknown"):
            print(f"  warning (optional): {cond['id']} is {status}")
    decision = "blocked" if blocking else "ready"
    print(f"decision={decision.upper()}")
    for b in blocking:
        print(f"  blocking: {b}")
    if opts.write:
        result.update({"decision": decision, "blocking": blocking, "team": team})
        result.setdefault("decided_by", "skill")
        write_json(opts.result, result)
    if opts.fix_plan:
        plan = build_fix_plan(result, team, checklist, given, decision, cfg)
        write_json(opts.fix_plan, plan)
        print(f"fix plan: {len(plan['actions'])} action(s) -> {opts.fix_plan}")
    return 0 if decision == "ready" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
