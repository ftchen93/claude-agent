---
name: definition-of-ready
description: Check a user story against the Definition of Ready (DoR) checklist and report ready or blocked before development and test case design start. Use when asked if a story is ready, ready for sprint, ready for dev or test design, or to run DoR.
---

# Definition of Ready

Checks that every required condition holds. **Any required condition that is not `met`
blocks the story, including `unknown`.** The script decides; you gather the evidence.

Paths are relative to this skill's directory. Resolve them to absolute paths, and run
each script as one simple command (no `cd`, `&&`, `;` or pipes), so it also works in
headless runs that only allow simple commands. If one command is denied, retry it as a
single simple command before concluding that commands are blocked.

## Inputs
- `qe-artifacts/<STORY-ID>/01-quality-report.json`. If it is missing, stop and tell the
  user to run **us-quality-gate** first.
- The story in the tracker (status, estimate, links, attachments, comments) if a tool is
  available; otherwise ask the user for each condition you cannot verify.

## Steps
1. Pick the checklist. Teams can register their own in `../../shared/config/gates.json`
   under `definition_of_ready.teams` (for example `platform`); otherwise the default
   `../../shared/rubrics/dor-checklist.json` applies. If the user names a team, or the
   project's CLAUDE.md does, or `QE_TEAM` is set, use that team's checklist and set
   `team` in the result. If you are unsure which team the story belongs to, ask.
2. For each condition, set `status` to `met`, `not_met`, `not_applicable` or `unknown`,
   with `evidence`: a link, field value, comment or the user's confirmation.
   - `quality_gate_passed`: read `decision` from 01-quality-report.json.
   - `not_applicable` is only valid for non-required conditions.
   - If you cannot verify a condition, mark it `unknown`. Do not assume it is met.
   - For each condition that is not met, name an `owner` if you can tell who should act
     (PO, Dev lead, QE, Env team).
3. Write `qe-artifacts/<STORY-ID>/02-dor-result.json` per
   `../../shared/schemas/dor-result.schema.json`.
4. Run:
   ```bash
   python3 scripts/check_dor.py qe-artifacts/<STORY-ID>/02-dor-result.json --write --fix-plan qe-artifacts/<STORY-ID>/02-dor-fix-plan.json
   ```
   Add `--team <name>` if a team was chosen. Exit 0 = ready, 1 = blocked, 2 = invalid
   (an unknown team or a condition not assessed: fix the input and run again).
5. Report READY or BLOCKED, then list the blockers with their owners.
6. If the story is blocked, offer the fix plan. Show every action in
   `02-dor-fix-plan.json` (id, owner, action, text) and ask once: **yes / edit / cancel**.
   - **yes:** apply the actions in order. `ask_user` means ask the question here and
     record the answer as evidence; `comment` and `add_label` go to the tracker if a tool
     is available, otherwise give the user the text to paste.
   - **edit:** change the list as the user asks, show it again, ask again.
   - **cancel:** apply nothing.
   After applying, update the evidence in `02-dor-result.json` and run the check again.
   Never set a condition to `met` as a fix; only new evidence can do that.

## Rules
- Never mark the story ready to "unblock" people; that is an override decision for a
  named person (`decided_by`, `override_reason`).
- Re-running is cheap. After blockers are fixed, run the check again rather than editing
  the result by hand.
