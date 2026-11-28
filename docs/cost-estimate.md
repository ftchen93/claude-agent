# Cost Estimate per Phase

Estimated Claude usage cost for running the `dev-workflow` and `qe-workflow` plugins across
the SDLC, per phase, per story and per month. For presenting a business case.

**Basis:**
- **Measured** costs come from real headless runs in November 2026 (Claude Code 2.1.x):
  the full demo flow in `demo/reference-run/` and the agent tests in
  [`lessons-learned.md`](lessons-learned.md). Each is the `total_cost_usd` that Claude Code
  reports, at API rates.
- **Real-codebase ranges** multiply the measured costs by **assumed** factors, because the
  demo is a ~100-line library. Real specs, diffs and logs are bigger. **A pilot should
  replace these assumptions.**
- Recalculate with your own volumes:
  `python3 tools/cost_estimate.py --stories 60 --reviews 2 ...`

> Your company may pay through seats or a committed-use agreement rather than per token.
> Treat these figures as the **usage-equivalent** cost, for comparing options and
> setting budgets.

---

## 1. Per phase, per story

| Phase | What runs | Measured (demo) | Real codebase (assumed range) |
|---|---|---:|---:|
| **Plan** | intent-capture ($0.68) + quality gate ($0.40) | **$1.08** | $1.10 – $1.50 |
| **Design** | spec-design ($0.53) + test-case-generation ($0.72) + DoR check (~$0.25, estimated) | **$1.50** | $1.80 – $3.40 |
| **Build** | implementation-plan ($0.61) + implement-with-tests ($0.77) + test-verifier ($0.08) | **$1.46** | $2.50 – $6.70 |
| **Review** | pr-reviewer ($0.56 × 3 reviews per story) + DoD check (~$0.20, estimated) | **$1.88** | $2.70 – $7.00 |
| **Total per story** | | **$5.92** | **$8 – $19** |

Build and Review vary most, because they scale with the size of the codebase and the diff.

## 2. Per event (pipeline side)

These happen per failure, not per story.

| Event | What runs | Measured | Real codebase (assumed) |
|---|---|---:|---:|
| Failed pipeline run | triage-analyst | **$0.08 – $0.15** | $0.25 – $0.60 |
| Self-heal (after approval) | self-heal-fixer | **$0.32** | $0.50 – $1.00 |
| Defect drafted | defect-raising | **$0.36** | $0.36 – $0.55 |

## 3. Per month: example team

Assumptions: 40 stories a month through the full flow, 3 PR review runs per story (each push
re-reviews), 30 failed pipeline runs triaged, 20% of those self-healed, 10 defects
drafted, and the 25-story eval suite run 3 times per case, 4 times a month.

| Phase | Measured basis | Real codebase (assumed range) |
|---|---:|---:|
| Plan | $43 | $43 – $60 |
| Design | $60 | $71 – $136 |
| Build | $58 | $101 – $268 |
| Review | $75 | $109 – $281 |
| Pipeline | $10 | $13 – $29 |
| Evals | $90 | $90 |
| **Total** | **$337** | **$427 – $864** |

Roughly **$8–22 per story all-in**, including pipeline and eval overheads.

## 4. What moves the cost

| Lever | Effect | Recommendation |
|---|---|---|
| **PR review runs per story** | Each push re-runs the review | Review on "ready for review" and on request, not every push. Going from 3 runs to 1 saves about a fifth to a quarter of the per-story cost |
| **Eval frequency** | 25 cases × 3 runs ≈ $22 per suite run | Run on skill changes plus weekly. Nightly would be about $680 a month |
| **Model per role** | Judges and fixers use Opus; triage and verification use Sonnet | Try Sonnet for spec and test design in the pilot and compare quality |
| **Diff and log size** | Review and triage scale with the input | Keep PRs small; have triage group by error signature (it already does) |
| **Retries and borderline gates** | Re-running a borderline gate doubles its cost | Re-run only scores within about 5 points of the threshold |
| **Budget caps** | Every headless run has `--max-budget-usd` | Keep the caps; they bound the worst case per run |

## 5. What this doesn't include

- **People's time** for the human gates (PO, engineer, code owner, approvals). These are
  where the savings or costs of the process change show up.
- **CI runner minutes**, and the time a developer spends in interactive sessions outside
  these steps.
- **Org policy skills** you add, which make the spec step longer.
- **The comparison against today's cost**: hours spent on story refinement, test design,
  triage and defect writing. Measure those baselines (see the metrics in the gap analysis)
  to turn this into a saving.

## 6. How to firm up the numbers

1. Pick a pilot team and run **5–10 real stories** through the flow.
2. Read each run's cost from its JSON result (`total_cost_usd`), or from the per-step
   results `demo/run_flow.sh` writes.
3. Replace `real_repo_multiplier` in `tools/cost-model.json` with the measured ratio
   (pilot cost ÷ demo cost) for each step.
4. Re-run `tools/cost_estimate.py` with the team's real volumes.
