# Step-by-Step: Comparing in the Company Environment

How to compare the company's QE/SDLC implementation with this reference repo using
**company Claude**, so that company material never leaves the company environment.

```
this repo (public, yours) ──copy in──> company environment ──> comparison results stay here
                                       (company Claude,         (company repo only)
                                        company repo)
        <── general ideas only, rewritten without company details ──
```

Expect about half a day: around 1 hour of setup, 1–2 hours for Claude's run, and 1–2 hours
to review and write up.

---

## Phase 0: Before you start (in this repo, with your own Claude)

**Step 1. Freeze the version you'll compare against.**
- Merge PR #1, or pick the latest commit on the branch.
- Note the commit SHA (and a tag, e.g. `v0.4.0`, if you create one). Every result in the
  comparison will refer to this version.

**Step 2. Check the reference works.**
```bash
python3 -m unittest discover -s tests        # all pass
claude plugin validate .                     # exits 0
```

**Step 3. Get permission, in writing.**
- Tell your manager what you're doing: "comparing our QE Claude setup with a public
  reference I built, in the company environment, results kept in the company repo".
- Ask whether company security needs to review or scan the reference before you bring it
  in. Many companies scan third-party code, even public code written by an employee.
- Confirm which company repo and branch you can write the comparison into.

---

## Phase 1: Bring the reference into the company environment

**Step 4. Check what company Claude allows.** In a company terminal:
```bash
claude --version
claude --help | grep -E "add-dir|plugin-dir"
```
Ask your platform team, or check, whether managed settings:
- block extra directories (`--add-dir`) or side-loaded plugins (`--plugin-dir`)
- restrict network access, e.g. github.com
- limit which plugin marketplaces are allowed

If something is blocked, use the fallback in step 5, and see *Troubleshooting*.

**Step 5. Copy the reference in, as a separate folder.**
Option A, if GitHub is reachable:
```bash
mkdir -p ~/work && cd ~/work
git clone https://github.com/<owner>/claude-agent.git ref-sdlc
cd ref-sdlc && git checkout <SHA-or-tag>       # the version from step 1
```
Option B, if it isn't: download the repo zip at that commit from GitHub on an allowed
machine, and copy it in the way your company permits.

**Don't** add this repo as a git remote of the company repo, and don't copy it *inside* the
company repo. Keep it as a separate, read-only reference folder.

**Step 6. Verify the copy.**
```bash
cd ~/work/ref-sdlc
git log -1 --format='%H %s'                   # matches the SHA from step 1
python3 -m unittest discover -s tests         # still passes here
```

---

## Phase 2: Prepare the company side

**Step 7. Make a working branch in the company repo.**
```bash
cd ~/work/<company-qe-repo>
git switch -c comparison/ref-sdlc
mkdir -p docs/comparison
```

**Step 8. Decide what Claude may do.** For the comparison, Claude only needs to read both
folders, run tests and write into `docs/comparison/`. The safest settings:
- Start in **default** permission mode, not auto or bypass, so you approve each write and
  command.
- Approve reads freely. Approve writes only into `docs/comparison/`. Approve only the
  test and validate commands from the prompt.
- **Deny any `git push`, network command or MCP tool** during this session.

---

## Phase 3: Run the comparison

**Step 9. Start company Claude in the company repo, with the reference readable.**
```bash
cd ~/work/<company-qe-repo>
claude --add-dir ~/work/ref-sdlc
```
Check that you're signed in with the **company** account (`/status` shows the account).

**Step 10. Paste the prompt.** Open `~/work/ref-sdlc/docs/comparison-prompt.md`, copy the
**full prompt**, and replace the two paths:
- `<path-to-company-implementation>`: the company repo, or the folder in it that holds the
  skills
- `<path-to-reference-repo>`: `~/work/ref-sdlc`

For a quick first look, use the short version in the same file first, then run the full one.

**Step 11. Watch the first few minutes.** Make sure that:
- it starts with the inventory (step 1 of the prompt), not with edits
- every write it asks for is under `docs/comparison/`
- the commands it asks to run are the read-only checks from the prompt

If it asks to push, fetch from the internet, or edit anything else, say no and remind it
of the rules in the prompt.

---

## Phase 4: Check the results (the important part)

**Step 12. Check every "not found" and "needs confirmation" row yourself.** A missing file
isn't always a missing practice: the company may do it in Jira, in CI config, or by hand.

**Step 13. Spot-check five rows** against the files they cite. If any citation is wrong,
ask Claude to recheck that whole section.

**Step 14. Check the gate rows (section C) carefully.** For each company gate, is the
decision made by a **person**, by the **model** alone, or by **code**? Gates decided by the
model alone, with nothing deterministic behind them, are the most important gaps to raise.

**Step 15. Check the cost section.** Rerun the calculator with the company's real volumes
in the company environment:
```bash
python3 ~/work/ref-sdlc/tools/cost_estimate.py --stories <n> --reviews <n> \
  --failed-runs <n> --heal-share <0.x> --defects <n> --eval-suites <n> --markdown
```
If the company has its own usage or cost data, prefer it, and say which you used.

---

## Phase 5 (optional): Try the reference plugins on a company sandbox

Only if steps 4 and 8 allow plugins, and only on a **non-production sandbox repo**, never on
real customer code or data.
```bash
cd ~/work/<sandbox-repo>
claude --plugin-dir ~/work/ref-sdlc/dev-workflow --plugin-dir ~/work/ref-sdlc/qe-workflow
```
Or run the demo inside the company environment, which uses no company code at all:
```bash
~/work/ref-sdlc/demo/setup.sh ~/work/shop-demo
~/work/ref-sdlc/demo/run_flow.sh ~/work/shop-demo 1 5
```
This shows colleagues the flow working on company infrastructure, and gives cost numbers
from the company's own account.

---

## Phase 6: Write up and present (inside the company)

**Step 16. Commit the comparison to the company branch.**
```bash
git add docs/comparison/
git commit -m "Compare QE Claude setup with reference <SHA>"
```
Open a PR in the **company** repo for your team to review.

**Step 17. Make a short deck or summary for the team**, kept inside the company:
1. What was compared: company version vs reference at `<SHA>`
2. Stage coverage map
3. Top 5 gaps, each with impact, effort and the reference file that shows one way
4. What the company version does better
5. Cost per phase, using company volumes
6. Proposed next step, e.g. "pilot gap #1 and #2 with team X for 2 sprints"

---

## Phase 7: Bring ideas back to this repo (carefully)

**Step 18. Only general ideas, rewritten from scratch.** If the company version does
something better:
- Write it down in your own words, as a general practice, e.g. "add a confidence band
  around the gate threshold".
- Leave out company names, systems, rubric wording, code, prompts, data and people.
- Never copy files, text or screenshots from the company environment into this repo or
  into your own Claude.
- If you're unsure whether something is general enough, ask your manager first.

**Step 19. Implement it here with your own Claude** as a normal change to this repo.

---

## Checklist

**Do**
- [ ] Use the **company** account and the company environment for anything involving
      company material
- [ ] Compare against a **fixed** reference version (SHA or tag)
- [ ] Keep the reference as a **separate read-only folder**
- [ ] Keep all results in the **company repo**
- [ ] Verify "not found" rows and spot-check citations yourself
- [ ] Get your manager's OK before you start, and before sharing results widely

**Don't**
- [ ] Paste company content into your personal Claude, this public repo, or any personal
      tool
- [ ] Push the comparison anywhere outside the company
- [ ] Run the reference plugins on production code or customer data
- [ ] Use auto or bypass permission modes for this session
- [ ] Copy company files into the reference folder

---

## Troubleshooting

| Problem | Likely cause | What to do |
|---|---|---|
| `--add-dir` is refused or ignored | Managed settings restrict directories | Put the reference folder inside an allowed workspace (still separate from the company repo's own files), or ask the platform team |
| `--plugin-dir` is refused | Side-loading is disabled by policy (`disableSideloadFlags`) | Skip phase 5, or ask the platform team to add the reference to the approved marketplace |
| Can't clone from GitHub | Network policy | Use option B in step 5 |
| Claude can't run `python3` | Not installed, or not allowed | The comparison still works without it; skip step 3 of the prompt and note that the checks weren't run |
| Results are shallow | Company implementation is spread over several repos | Add each with another `--add-dir`, and name them all in the prompt |
| Claude guesses instead of citing | The prompt's rules were dropped | Remind it: "every claim needs a file path; say not found rather than guess" |
| The run is long or costly | Large repos | Run the short prompt first, then the full prompt one section at a time |
