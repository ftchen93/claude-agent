# Lessons Learned Building the QE and Dev Plugins

Non-obvious things we found while building and testing `qe-workflow` and `dev-workflow`
with Claude Code (version 2.1.x, November 2026). Each one says what happened, how we saw
it, and what we did. Use this list to check whether another implementation has the same
problems. Behaviour may change in later Claude Code versions, so re-check before relying
on any of it.

## Plugin agents and skills

| # | Lesson | Evidence | What we did |
|---|---|---|---|
| 1 | **Plugin agents ignore `permissionMode`, `hooks` and `mcpServers`** in their frontmatter. `tools`, `disallowedTools`, `model`, `effort`, `maxTurns`, `skills` and `isolation` load without warnings | Debug log: "sets permissionMode, which is ignored for plugin agents" | Limits come from `--allowedTools` and `--permission-mode dontAsk` in headless runs; hooks go in settings |
| 2 | **An agent's `tools` list must include `Skill`**, or it can't load skills, and it starts searching the filesystem for them | The triage agent ran `find / -name SKILL.md` and was denied | Added `Skill` to every agent that uses skills, and told each agent to load its skill first |
| 3 | We couldn't confirm that the `skills:` frontmatter field **preloads** a skill | Without the `Skill` tool, the agent didn't have the skill; with it, the agent called Skill explicitly | Kept `skills:` for documentation, but rely on an explicit "load this skill first" step |
| 4 | Plugin agents are **namespaced**: `--agent qe-workflow:triage-analyst`, not `triage-analyst` | `claude plugin validate` lists `agents: qe-workflow:...` | Used namespaced names everywhere |
| 5 | **`isolation: worktree` didn't apply** when the agent ran as the main session with `--agent` | The self-heal simulation committed on a branch in the normal checkout; `git worktree list` showed one | Fine for CI (the checkout is disposable). Isolation matters when the agent is a *subagent* in a developer's session |
| 6 | Skill paths are relative to the skill directory, and the model must resolve them | Early runs used paths from a stale copy of the plugin elsewhere on disk | Told skills to resolve paths from the base directory the Skill tool reports |

## Headless runs and permissions

| # | Lesson | Evidence | What we did |
|---|---|---|---|
| 7 | Under `--permission-mode dontAsk`, **chained shell commands are denied** even when each part would be allowed: `Bash(python3:*)` doesn't match `cd x && python3 ...` | Repeated denials for `cd ...; ls ...; cat ...` | Every skill and agent says: one simple command, absolute paths, no `cd`, `&&`, `;` or pipes |
| 8 | After **one** denied command, the model may conclude that **all** commands are blocked, and skip required steps (it read the check script instead of running it) | `spec-design` reported "commands are blocked" after a single denial | Added "if one command is denied, retry it as a single simple command" to every skill; CI re-runs the checks anyway |
| 9 | **The model rewords commands**, e.g. `npx --no-install playwright test` instead of `npx playwright test`, which then doesn't match the allowlist | Self-heal re-run denied | Put the exact command in one variable used in both the prompt and the allowlist |
| 10 | `claude -p` **waits 3 seconds for stdin** if stdin is a pipe, and prints a warning | "no stdin data received in 3s" in the output | Added `< /dev/null` to every headless run |
| 11 | A **missing tool in the allowlist** fails quietly: the model works around it or gives up on that step (`spec-design` couldn't revise its draft without `Edit`) | Edit denied four times | Reviewed each allowlist against what the skill needs to do |

## Deterministic checks and hooks

| # | Lesson | Evidence | What we did |
|---|---|---|---|
| 12 | **Model output formats drift.** The spec writer labelled new criteria `AC-6 (new): ...`, and the parser only matched `AC-6:`, so those criteria were silently ignored | `spec-design` noticed it in its own reply | Parser accepts a label after the ID; the template says where labels go; a unit test covers it |
| 13 | **Hooks only see Claude's file tools.** `guard_edits.py` sees Edit, Write and MultiEdit, but not `sed -i` or `>` through Bash | By design | Documented; keep Bash on an allowlist in sessions where it matters |
| 14 | A hook must **fail open on bad input** (garbage stdin), or it breaks every session | Unit test | Hook exits 0 when it can't parse its input |
| 15 | When a hook blocked an edit, Claude **didn't try to get around it** with a shell command, and suggested checking the product code instead | Real-session test | None needed; this is the behaviour we wanted |
| 16 | Re-running the guardrail **outside the model** (in the CI job, on the exact branch to be pushed) is cheap and removes the need to trust the agent's own check | Self-heal simulation | Kept the guardrail in both the agent and the job |

## Model behaviour worth knowing

| # | Lesson | Evidence | What we did |
|---|---|---|---|
| 17 | **Independent reviewers find more than you plant.** The PR reviewer found both planted problems plus a real crash, missing wiring and a missing lock | Seeded PR test | Findings inform the code owner; nit cap and tally keep the noise down |
| 18 | Agents are **honest about what they couldn't do** when told to be: "NOT VERIFIED", "not validated, Bash was denied" | Verifier and triage runs | Kept "never claim what you didn't run" in every agent |
| 19 | The model's **confidence labels are reasonable but not proof**. Triage rated a product bug "medium" because there was no run history | Triage runs | Code re-checks the routing; low confidence always goes to a person |
| 20 | Spec writing **adds acceptance criteria and concerns** beyond the intent (seven new ACs, nine concerns) | `spec-design` runs | Good for coverage, but the PO must review the additions; new ACs are marked |

## From the end-to-end demo run (28 Nov 2026)

| # | Lesson | Evidence | What we did |
|---|---|---|---|
| 21 | **The gate is not stable near the threshold.** The same intent scored 67.5 (fail) and then 73.8 (pass), against a threshold of 70 | `demo/reference-run/step-results/1-intent.md` vs step 2 | Calibrate with QE-scored stories; run borderline stories more than once; consider a "needs a person" band around the threshold |
| 22 | **Scripts that run `git add -A` commit their own logs** | The first demo run committed `flow-log/` into the feature diff | Logs now go outside the repo (`<workdir>.flow-log/`) |
| 23 | The reviewer **holds the process to REVIEW.md** even when the context makes it moot: it flagged "Proof output not in the PR" in a local demo with no PR | Step 8 of the demo | Fine: in real use the coding session pastes the Proof into the PR |
| 24 | **Triage used git history well.** Given `git log`, it named the exact commit that broke rounding | Step 9 of the demo | Give triage read access to recent commits |
| 25 | The coding session **marked assumed rules in the tests** (rules the PO hadn't confirmed) and listed them | Step 6 of the demo | Worth asking for explicitly in `implement-with-tests` |

## Cost (measured per run, Nov 2026)

| Run | Cost (USD) |
|---|---|
| test-verifier | 0.06 |
| triage-analyst (sample report) | 0.08–0.12 |
| us-quality-gate / story-gatekeeper | 0.27–0.30 |
| pr-reviewer (small PR) | 0.30 |
| self-heal-fixer (one locator) | 0.32 |
| spec-design | 0.40–0.49 |

A **full 10-stage run** on the demo feature cost **$4.86**: intent 0.68, gate 0.40,
spec 0.53, test design 0.72, plan 0.61, implement 0.77, verify 0.08, review 0.56,
triage 0.15, defect 0.36.

These are single small cases; real repos with large diffs or logs cost more. Use
`--max-budget-usd` on every headless run.

## Tooling notes

- `claude plugin validate <path>` checks manifests, skills and agents. It exits 0 even
  with "directory" warnings (missing LICENSE, no icon), which only matter for submission
  to the public plugin directory.
- `claude plugin eval` exists and runs eval suites in its own format
  (`evals/**/case.yaml` or `prompt.md` plus graders). We used our own runner instead; it's
  worth evaluating as a replacement.
- `claude --debug-file <path>` was the quickest way to see why something was ignored or
  denied.
- GitHub `workflow_run` workflows have access to secrets, so skip runs from forks:
  their reports are untrusted input to the model.
