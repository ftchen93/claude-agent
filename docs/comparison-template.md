# Comparison Template: Company QE/SDLC Implementation vs This Repo

Use this in the **company environment** (company Claude account, company repo). The
"This repo" column is already filled in. Fill in the "Company" column, rate the gap, and
note what to do. The rows mirror the gap analysis, so the results drop straight into it.

**Keep it structure-level.** Describe *how* the company version works (which stages exist,
what decides each gate, what is enforced by code). Don't paste rubric wording, real stories,
system names or data into anything outside the company environment.

**Gap rating:** `=` same or better · `minor` small difference · `major` missing or weaker
· `n/a` deliberately not needed.

---

## How to fill it in with company Claude

The full prompt, with setup steps, is in [`comparison-prompt.md`](comparison-prompt.md).
The short version: open a session in the company repo that holds the company
implementation, with this repo cloned next to it, and give Claude a prompt like:

```
Compare our QE/SDLC implementation in <path> with the reference in <path-to-this-repo>.
Fill in docs/comparison-template.md: for each row, describe how ours works in the Company
column (structure only), rate the gap (=, minor, major, n/a), and write a one-line action.
Cite file paths from our implementation as evidence. Don't guess: write "not found" when
our implementation has no equivalent. Then list the top 5 gaps by impact.
```

Check its "not found" rows yourself: a missing file isn't always a missing practice.

---

## A. Coverage and shape

| # | Dimension | This repo | Company | Gap | Action |
|---|---|---|---|---|---|
| A1 | Stages covered | Plan, Design, Build, Review (dev-workflow) + quality gate, DoR, test design, feasibility, automation, triage, self-heal, defects, DoD (qe-workflow) | | | |
| A2 | Flow shape | A loop: each accepted artifact triggers the next stage; production findings start a new intent | | | |
| A3 | When test design happens | Design stage, from spec.md, in parallel with spec review | | | |
| A4 | Who writes automated tests | The coding session, with the code, for the TC IDs in plan.md's Proof | | | |
| A5 | Packaging | Two plugins in one marketplace (skills, agents, scripts, templates) | | | |
| A6 | End-to-end demo | `demo/`: a full 10-stage run on a toy project, with outputs and costs ($4.86) | | | |

## B. Artifacts and traceability

| # | Dimension | This repo | Company | Gap | Action |
|---|---|---|---|---|---|
| B1 | Plan artifact | `sdlc/<ID>/intent.md` with draft AC-n | | | |
| B2 | Design artifact | `spec.md`, with required Areas of concern and policy compliance table | | | |
| B3 | Build plan | `plan.md`, with Files, Order, Risks, Alternatives, Proof (TC IDs), Deviations | | | |
| B4 | QE records | `qe-artifacts/<ID>/0N-*.json`, each with a JSON Schema | | | |
| B5 | ID chain | AC-n → TC-nnn → test titles → triage → defects, IDs never renumbered | | | |
| B6 | Source of truth | Not yet decided (repo, tracker, or linkage) | | | |
| B7 | Audit trail | Git history of artifacts; PR history for review; CI artifacts for triage and heal | | | |

## C. Gates: what decides, what enforces

| # | Gate | This repo: decided by | This repo: enforced by | Company | Gap | Action |
|---|---|---|---|---|---|---|
| C1 | Story/intent quality | PO accepts; score is a confirming check | `score_gate.py` (weights, threshold, hard fails in config) | | | |
| C2 | Spec complete | PO (tech lead for higher risk) | `check_sdlc.py spec` (sections, concerns, AC carry-forward) | | | |
| C3 | Definition of Ready | Automatic at spec acceptance; person for blockers | `check_dor.py` (`unknown` blocks) | | | |
| C4 | Plan proves every AC | Engineer | `check_sdlc.py plan` (P1 cited, ACs covered) | | | |
| C5 | Tests not weakened | Always | `guard_edits.py` hook + review QE pass + `check_heal_diff.py` | | | |
| C6 | Merge | Code owner | Branch protection; review findings inform only | | | |
| C7 | Self-heal | Person approves the environment, then reviews the draft PR | `triage_summary.py` eligibility + guardrail in agent and job | | | |
| C8 | Testing complete (DoD) | Automatic check; person for overrides | `check_dod.py` (coverage, pass rate, open defects) | | | |
| C9 | Overrides | Named person + reason, recorded in the artifact | Schema fields `decided_by`, `override_reason` | | | |

## D. Agents and the model's role

| # | Dimension | This repo | Company | Gap | Action |
|---|---|---|---|---|---|
| D1 | Independent judges | `story-gatekeeper`, `pr-reviewer`, `test-verifier` (fresh context, no write access where possible) | | | |
| D2 | Big-input handling | `triage-analyst` reads logs in its own context and returns only the routed file | | | |
| D3 | Where the model decides | Judgment only: scoring evidence, classification, writing. Thresholds and routing are code | | | |
| D4 | Model choice per role | Opus for judges and fixers, Sonnet for triage and verification | | | |

## E. Safety and permissions

| # | Dimension | This repo | Company | Gap | Action |
|---|---|---|---|---|---|
| E1 | Headless permissions | `--permission-mode dontAsk` + explicit `--allowedTools`; single commands only | | | |
| E2 | Write access in CI | Claude never pushes; the job pushes after deterministic checks; PRs are drafts | | | |
| E3 | Untrusted input | Fork runs skipped; diff content treated as data; prompt injection reported as a finding | | | |
| E4 | In-session enforcement | PreToolUse hook (must live in settings; plugin agents ignore hooks) | | | |
| E5 | Org-level controls | Not included: managed settings, sandbox, approved marketplace (playbook example only) | | | |
| E6 | Spend control | `--max-budget-usd` per run, job timeouts | | | |

## F. Quality of the system itself

| # | Dimension | This repo | Company | Gap | Action |
|---|---|---|---|---|---|
| F1 | Script tests | 37 unit tests plus the demo's own suite; Plugin CI on every PR (no API key) | | | |
| F2 | Skill evals | Quality-gate eval kit (accuracy, calibration, consistency over runs); CI example gates skill changes | | | |
| F3 | Eval calibration | 25 invented stories, a scoring sheet and an importer ready (`qe-workflow/evals/calibration/`); **not yet scored by a QE** | | | |
| F4 | Incident → eval | Documented in the gap analysis; not automated | | | |
| F5 | Metrics | Defined in the gap analysis (leading and lagging per area); not yet collected | | | |
| F6 | Cost per run | Measured: about $0.06 to $0.50 per agent run (see lessons learned) | | | |

## G. Integration

| # | Dimension | This repo | Company | Gap | Action |
|---|---|---|---|---|---|
| G1 | Tracker (Jira etc.) | Through MCP if connected; otherwise pasted input | | | |
| G2 | Test management (TestRail, Xray) | Push after human approval, if connected | | | |
| G3 | CI platform | GitHub Actions examples; commands are plain `claude -p`, portable to others | | | |
| G4 | Org policy skills | Applied by `spec-design` if installed; it says so when none are | | | |

---

## Summary (fill in after the table)

**Top 5 gaps by impact**
1.
2.
3.
4.
5.

**Things the company version does better** (worth bringing back here)
-

**Decision:** adopt pieces / merge / replace / no change, with the reason:
