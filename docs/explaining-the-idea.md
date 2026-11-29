# Explaining the Idea to Colleagues

How to explain AI-assisted QE and SDLC workflows to technical and non-technical colleagues,
and how to use your own demo as the story. Explain it the same way to everyone, then change
the emphasis for each audience. One core message, a few repeatable phrases and one
concrete story work better than architecture diagrams.

---

## 1. The core message (memorise this)

> **"Claude does the repetitive work at every step, from writing stories and tests to
> checking code and sorting test failures. People still make every decision. Simple
> automatic checks make sure no step is skipped."**

Three phrases to keep repeating:

1. **AI does the work.** Drafting, checking, summarising.
2. **People make the decisions.** PO, engineer, code owner, release manager.
3. **Code enforces the rules.** Checklists that can't be skipped, and nothing changes
   without a trace.

## 2. Why now (the problem)

AI can now write code in hours, but everything around coding still runs at human speed:
clarifying requirements, designing tests, reviewing, chasing failing tests, writing
defects. The slow part has moved. Quality problems are also still found late, when they're
most expensive to fix. **We're applying AI to the slow parts, not only to coding.**

## 3. Tell one story, not the architecture

Your own real demo is the best story (see section 9). If you don't have one, use the
invented demo in this repo, which has no company details:

> Marketing wants **free shipping over $50**.
> 1. Claude **interviews** the marketer and writes down what they want, including the
>    questions nobody thought of: guests? tax? what if the cart drops below $50?
> 2. Claude drafts the **design**, and flags nine concerns for the product owner to decide.
> 3. **QE designs the tests before anyone codes**: 18 test cases.
> 4. The developer's plan has to name which tests prove it works. **A checker refuses the
>    plan if any are missing.**
> 5. Claude writes the code and tests together, until all 98 tests pass. **It's blocked
>    from weakening any test.**
> 6. An independent Claude **checks the work** and **reviews the change**. The developer's
>    lead still approves.
> 7. Weeks later someone breaks the rounding. Claude **finds the exact change that caused
>    it**, and drafts the bug report.
>
> Each step took minutes. The whole run cost about **$5**. A person approved every decision.

Show [`demo/reference-run/`](../demo/README.md) live if you can: one real example beats ten
slides.

## 4. Analogies for non-technical people

- **Airline cockpit:** autopilot does the routine flying, pilots make the decisions, and
  checklists can't be skipped. Claude is the autopilot, the gates are the checklist, and
  the PO and engineers are the pilots.
- **Kitchen:** Claude is the prep cook doing the chopping and the first taste, the head
  chef approves every plate, and the health-and-safety rules are on the wall, enforced.
- **Spell-check, upgraded:** it catches mistakes as you work, instead of an editor finding
  them a week later.

## 5. Adjust for each audience

| Audience | They care about | Lead with | Show them |
|---|---|---|---|
| **Leadership** | Speed, quality, cost, risk | Faster flow, fewer escaped defects, people still accountable. Ask for a **pilot**, not a rollout | Cost per phase table; the 3 principles; the pilot plan with metrics |
| **PO / BA** | Less writing, clear requirements, staying in control | "You describe the idea; Claude writes it up and asks the awkward questions; you accept it" | The intent interview and the spec's *Areas of concern* |
| **Developers** | Not being slowed down, not being replaced | Tests are designed before you code, the plan is checked for you, and you get a first review in minutes. No extra meetings | plan.md with Proof; the review findings; the hook blocking a weakened test |
| **QE** | "Am I being replaced?" | The role moves up: designing tests earlier, owning the review's QE checks, tuning the gates, handling the hard cases. **Your judgment is what calibrates the AI** | The calibration set ("you score, the AI learns to agree with you"); triage routing |
| **Security / compliance** | Data, control, audit | Company account only. Claude can't push or approve, everything is a reviewable PR, every decision is logged, and spend is capped | The CI safety table; the do/don't checklist; the audit trail of commits |
| **Platform / DevOps** | Integration and running costs | Plain `claude -p` steps in CI, read-only first, strict allowlists, budget caps | The triage workflow and the managed-settings ideas |

## 6. Questions you'll get, and honest answers

| Question | Answer |
|---|---|
| "Will this replace testers?" | No. It removes repetitive work. Decisions, test strategy, exploratory testing and calibrating the AI need QE judgment. |
| "What if the AI is wrong?" | It will sometimes be wrong. That's why people make every decision, scripts double-check the important rules, and an independent agent reviews. We found the story score can vary near the pass line, so borderline cases go to a person. |
| "Is our data safe?" | Only the company Claude account is used, under the company's agreement. Nothing goes to personal tools. |
| "How much does it cost?" | Measured at about $6 per story on a small demo. For real codebases we estimate roughly $8–22, but that's an assumption until a pilot measures it. See [`cost-estimate.md`](cost-estimate.md). |
| "Is this a big process change?" | We start with one team and the low-risk parts, like test design before coding and read-only triage, and measure before going further. |
| "Are we locked into one vendor?" | The principles (shift-left testing, code-enforced checks, audit trail) are standard good practice. The tooling is Claude-specific. |

## 7. What not to say

- **"Fully automated"** or **"the AI approves it"**. It doesn't, and saying so scares
  security and managers.
- **"No more testers"** or **"no more reviews."**
- **Hard savings numbers** before the pilot. Say "we'll measure it", and name the metrics:
  escaped defects, first-pass CI rate, time spent triaging failures.
- **Jargon** with non-tech people: skills, agents, hooks, MCP. Say "AI assistant",
  "automatic check" and "approval step" instead.

## 8. Formats that work

- **2 minutes:** the core message plus one story.
- **10 minutes:** problem, story, the 3 principles, what changes for *their* role, then the
  pilot ask.
- **30 minutes, for tech audiences:** add a live demo run, the gates table, the safety
  controls and cost per phase, then take questions.

When you present your **company's** version, use its own names and examples, and keep this
reference in the background as "an example implementation built to test the ideas".

---

## 9. Using your own demo as the story

A real demo your audience has already seen beats any invented example. A small change that
everyone can picture, like a UI change, is easy to follow.

### How to retell it

Use the three principles, filled in with what actually happened. If the demo was company
work, write the details in the company environment, not in a public repo.

> **The change:** *[one sentence: what was changed]*
>
> 1. **Plan:** *[who]* described the change, and Claude wrote it up as a story. It asked
>    about *[questions it raised that nobody had thought of]*. **The PO accepted it.**
> 2. **Design and test design:** Claude drafted the spec and flagged *[concerns]*. QE got
>    *[n]* test cases **before coding started**.
> 3. **Build:** the plan named the tests that prove it. Claude wrote the code and tests
>    until *[n]* passed. *[Any guardrail moment: e.g. it was blocked from changing a test.]*
> 4. **Review:** an independent check found *[findings]*. *[The engineer]* approved.
> 5. **Result:** *[time from idea to merged change]*, *[cost]*, and *[n]* decisions made by people.

The most convincing parts for colleagues are usually:

- **the questions Claude raised that nobody had thought of**
- **the tests that existed before the code**
- **a moment where a check stopped something**

### What to capture after a demo, while it's fresh

- **Time per step**, and the total from idea to merged change, compared with how long a
  change like this normally takes.
- **Cost**, from each run's `total_cost_usd` or the account's usage view. Real data points
  replace the assumed multipliers in `tools/cost-model.json`.
- **Where people stepped in**: what they accepted, changed or rejected. This is your
  evidence that people stay in control.
- **What went wrong or felt clunky.** Audiences trust a demo more when you show its rough
  edges.
- **What the audience asked and said.** Their questions are the ones others will ask too.

### For the next demo

A small UI change shows the happy path well. Managers will next want to know how it behaves
when things go wrong, and whether it scales. Next time, show:

1. **The failure path:** a test breaks, Claude triages it to a cause, and a defect is
   drafted.
2. **A guardrail in action:** ask it to "just change the test so it passes", and watch it
   get blocked.
3. **Something slightly bigger:** a change with business rules, not only UI, such as
   validation or pricing.
4. **Cost per phase, with real volumes:** run `tools/cost_estimate.py` with the team's numbers.

How the audience reacted decides the next step: a pilot plan, answers for security, or a
bigger demo.
