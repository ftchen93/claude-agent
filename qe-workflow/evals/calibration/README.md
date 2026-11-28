# Calibration set for the user story quality gate

25 **invented** user stories from different domains. **You score them**, and your scores
become the expected results the `us-quality-gate` skill is evaluated against. No real
company data is involved, so you can do this anywhere.

## Steps

1. **Score each story** in `scoring-sheet.csv`: open it in a spreadsheet, or edit it as
   text. Use the anchors in `../../shared/rubrics/us-quality-rubric.md`.
   - Give each criterion a score from 0 to 4, or `NA` where N/A is allowed
     (`non_functional`, `ux_reference`) and the criterion really doesn't apply.
   - Put your name in `scorer`, and anything notable in `notes`.
   - **Don't read `design-notes.md` until you've finished.** It says what each story was
     built to test, and would bias your scores.
   - Better still, ask a second QE to score the stories independently: add their rows
     with the same `story_id` and a different `scorer`. The import reports where you
     disagree, which tells you how far even people agree on the rubric.
2. **Import the scores:**
   ```bash
   python3 import_scores.py scoring-sheet.csv
   ```
   This validates your scores and writes `cases/CAL-xx/{story.md,expected.json}`. The
   total and decision are computed with the same code as the gate (`score_gate.py`), so
   pass/fail has exactly one definition.
3. **Run the eval** (3 runs per story; about $0.30 a run, so roughly $20–25 for all 25):
   ```bash
   CASES_DIR=qe-workflow/evals/calibration/cases \
     qe-workflow/evals/us-quality-gate/run_skill.sh ./out 3
   python3 qe-workflow/evals/us-quality-gate/run_eval.py ./out --cases qe-workflow/evals/calibration/cases
   ```
   Run these from the repo root. `run_eval.py` reports decision accuracy, whether the
   score lands in range, consistency across runs, and **per-criterion agreement** with you
   (within ±1).
4. **Tune.** Where the skill disagrees with you, decide who's right:
   - If the skill is wrong, sharpen the anchors in `us-quality-rubric.md`.
   - If the threshold or weights are wrong, change `gates.json` or `us-quality-rubric.json`.
   - If your score was off, fix the sheet.

   Re-import and re-run after each change. Don't edit `expected.json` by hand.

## Files
- `stories/`: the 25 stories (CAL-01 to CAL-25)
- `scoring-sheet.csv`: blank sheet, one row per story
- `import_scores.py`: sheet → eval cases
- `design-notes.md`: what each story was designed to test (**read after scoring**)
