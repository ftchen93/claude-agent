# Demo: the full SDLC loop on a small checkout library

`shop-checkout/` is a tiny Python library (cart, promo codes, shipping, totals) with an
11-test suite, a filled-in `CLAUDE.md` and `REVIEW.md`, and a protected generated file.
Everything is invented. Use it to try `dev-workflow` and `qe-workflow` end to end before
comparing them with anything else.

| File | What it is |
|---|---|
| `shop-checkout/` | The demo project's starting state |
| `setup.sh` | Makes a fresh standalone git copy, with the edit-guard hook wired in |
| `brief-PAY-102.md` | The originator's brief for the demo feature: free standard shipping over $50 |
| `run_flow.sh` | Runs all ten stages headlessly. **Human decisions are simulated** and labelled |
| `WALKTHROUGH.md` | How to run it yourself, interactively or headless |
| `reference-run/` | The outputs of a full run on 28 Nov 2026, with costs |

## Reference run results (28 Nov 2026, total $4.86)

| # | Stage | Result | Cost |
|---|---|---|---|
| 1 | intent-capture | intent.md with 9 ACs and open questions; its own confirming gate scored **67.5 (fail)** | $0.68 |
| 2 | quality gate (story-gatekeeper) | **73.8, pass** on the same intent: see the note below | $0.40 |
| 3 | spec-design | spec.md, 11 ACs, concerns with owners; SPEC CHECK OK | $0.53 |
| 4 | test-case-generation | 18 test cases (15 automated, 1 regression, 2 exploratory); schema valid | $0.72 |
| 5 | implementation-plan | plan.md; PLAN CHECK OK (every P1 cited, every AC covered) | $0.61 |
| 6 | implement-with-tests | 2 new modules or changes, 2 new test files; **98 passed**; no existing test or protected file touched | $0.77 |
| 7 | test-verifier | **VERIFIED**: every automated TC passing, evidence per TC | $0.08 |
| 8 | pr-reviewer | `important=1 nit=5 qe_gaps=1`: the Important finding was "Proof output not in the PR" (fair: no PR in a local demo) | $0.56 |
| 9 | triage-analyst | A later refactor broke promo rounding. Triage classified it as **product_bug, high confidence**, and named the commit that caused it | $0.15 |
| 10 | defect-raising | Draft defect: title, steps, expected vs actual, severity High, links to PAY-101 / TC-002 / run | $0.36 |

**Note on steps 1 and 2:** the same intent scored either side of the threshold (67.5, then
73.8). Single runs near the threshold aren't reliable. Calibrate the gate (see
`qe-workflow/evals/calibration/`), run it more than once for borderline stories, and
consider sending scores within about 5 points of the threshold to a person.

Human acceptance (PO accepts the intent and the spec, engineer accepts the plan) was
**simulated** by the script and is labelled "SIMULATED for demo" in every artifact and commit.
