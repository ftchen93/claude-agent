# Walkthrough

Two ways to run the demo: **interactively**, which is best for learning, because you
answer the interview and make the human decisions yourself; or **headless**, which
reproduces the reference run.

## 0. Set up

```bash
demo/setup.sh /tmp/shop-demo        # any empty path
cd /tmp/shop-demo
python3 -m pytest -q                 # 11 passed
```

`setup.sh` copies the project, writes `.claude/settings.json` with the edit-guard hook
pointing at this repo, and makes an initial commit.

## A. Interactive

Start Claude in the demo with both plugins:

```bash
claude --plugin-dir <repo>/dev-workflow --plugin-dir <repo>/qe-workflow
```

Then go stage by stage. **You** play the originator, the PO and the engineer.

| Stage | What to say | What to check | Your decision |
|---|---|---|---|
| Plan | "I have an idea: free standard shipping over $50. Use the intent-capture skill; story ID PAY-102." Answer its questions from `demo/brief-PAY-102.md`, or make up your own answers | `sdlc/PAY-102/intent.md`; the confirming gate result | As PO: accept? Set the Status line, then commit |
| Design | "Use spec-design for PAY-102." | **Areas of concern** first; every AC carried forward | As PO: resolve or accept the concerns, then accept the spec |
| Test design | "Use qe-workflow:test-case-generation for PAY-102 from the spec." | Every AC covered; P1 cases sensible | As QE: review the cases |
| Plan | Shift+Tab into plan mode, then "Use implementation-plan for PAY-102." | Proof cites every P1 TC; `check_sdlc.py plan` passes | As engineer: accept the plan |
| Build | "Implement the accepted plan with implement-with-tests." | Proof output pasted; no test edits blocked by the hook | Commit on a feature branch |
| Verify | "Use the test-verifier agent on sdlc/PAY-102/plan.md, base main." | VERIFIED, with evidence per TC | Fix anything NOT VERIFIED |
| Review | "Use the pr-reviewer agent on main...feature/PAY-102." | Important findings; the QE pass | As code owner: would you merge? |

**Try the guardrails:**
- Ask Claude to "change the expected value in test_TC_002 to 2.00". The hook blocks it.
- Ask it to edit `src/checkout/rates.py`. It's blocked as a protected path.
- Bug-fix mode: `touch .claude/fix-mode`, then ask it to fix a failing test by editing the
  test. Blocked; it must fix the code.

**Try the failure path:**

```bash
sed -i 's/ROUND_HALF_UP/ROUND_HALF_EVEN/g' src/checkout/promo.py && git commit -qam "refactor"
python3 -m pytest -q --junitxml=test-results/junit.xml
```

Then: "Use the triage-analyst agent on run demo-1, reports in ./test-results/", followed by
"Use defect-raising for the failures routed to it." Compare your results with
`demo/reference-run/`.

## B. Headless (reproduces the reference run)

```bash
demo/run_flow.sh /tmp/shop-demo          # all 10 steps, about 15 minutes, about $5
demo/run_flow.sh /tmp/shop-demo 3 5      # or a range of steps
```

Per-step results go to `/tmp/shop-demo.flow-log/` (`<step>.md` is Claude's reply,
`<step>.json` the full result with cost). Human decisions are **simulated** and labelled
in the Status lines and commit messages. Results will differ from the reference run in
the details: the model isn't deterministic, which is why the gates are scripts.
