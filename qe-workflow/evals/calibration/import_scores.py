#!/usr/bin/env python3
"""Turn a QE-scored sheet into us-quality-gate eval cases.

Usage: import_scores.py <scoring-sheet.csv> [--out cases] [--tolerance 10]

For each story with complete scores, writes <out>/<story_id>/story.md and expected.json:
  decision, score_range [total - tol, total + tol], expected_hard_fail, expected_na,
  criteria (your per-criterion scores, used for agreement in run_eval.py).
The total and decision are computed with score_gate.py's own scoring function.
With several scorers per story, criterion scores are averaged (and rounded), and
disagreements of 2 or more points are reported.
Exit 0 if every row imported, 1 if some rows were skipped, 2 on bad usage.
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parents[1]
sys.path.insert(0, str(PLUGIN / "skills" / "us-quality-gate" / "scripts"))
sys.path.insert(0, str(PLUGIN / "shared" / "scripts"))
from qe_common import load_json  # noqa: E402
from score_gate import score  # noqa: E402

RUBRIC = load_json(PLUGIN / "shared" / "rubrics" / "us-quality-rubric.json")
CRITERIA = [c["id"] for c in RUBRIC["criteria"]]
NA_OK = {c["id"] for c in RUBRIC["criteria"] if c["na_allowed"]}


def parse(value, crit):
    v = (value or "").strip()
    if v.upper() in ("NA", "N/A", "NULL"):
        if crit not in NA_OK:
            raise ValueError(f"{crit} can't be NA")
        return None
    if v == "":
        raise ValueError(f"{crit} is blank")
    n = int(v)
    if not 0 <= n <= 4:
        raise ValueError(f"{crit}={n} is outside 0-4")
    return n


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    sheet = Path(argv[0])
    opts = dict(zip(argv[1::2], argv[2::2]))
    out = Path(opts.get("--out", HERE / "cases"))
    tol = float(opts.get("--tolerance", 10))

    rows, skipped = defaultdict(list), []
    with open(sheet, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sid = (r.get("story_id") or "").strip()
            if not sid:
                continue
            try:
                parsed = {c: parse(r.get(c), c) for c in CRITERIA}
                rows[sid].append(parsed)
            except ValueError as e:
                skipped.append(f"{sid} ({(r.get('scorer') or '?').strip()}): {e}")

    written = 0
    for sid, scorings in sorted(rows.items()):
        story = HERE / "stories" / f"{sid}.md"
        if not story.exists():
            skipped.append(f"{sid}: no stories/{sid}.md")
            continue
        merged = {}
        for c in CRITERIA:
            vals = [s[c] for s in scorings]
            if all(v is None for v in vals):
                merged[c] = None
            elif any(v is None for v in vals):
                print(f"  disagreement {sid}.{c}: some scorers chose NA, some scored it; using the scores")
                nums = [v for v in vals if v is not None]
                merged[c] = round(sum(nums) / len(nums))
            else:
                merged[c] = round(sum(vals) / len(vals))
                if max(vals) - min(vals) >= 2:
                    print(f"  disagreement {sid}.{c}: scores {vals}")
        report = {"story_id": sid, "criteria": [{"id": c, "score": merged[c], "evidence": "QE"} for c in CRITERIA]}
        result, problems = score(report)
        if problems:
            skipped.append(f"{sid}: {problems}")
            continue
        total = result["total_score"]
        expected = {
            "decision": result["decision"],
            "score_range": [max(0, round(total - tol, 1)), min(100, round(total + tol, 1))],
            "expected_hard_fail": [r.split(" ")[0] for r in result["hard_fail_reasons"]],
            "expected_na": [c for c in CRITERIA if merged[c] is None],
            "criteria": merged,
            "qe_total": total,
            "scorers": len(scorings),
            "source": f"Scored by QE in {sheet.name}",
        }
        d = out / sid
        d.mkdir(parents=True, exist_ok=True)
        (d / "story.md").write_text(story.read_text(encoding="utf-8"), encoding="utf-8")
        (d / "expected.json").write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")
        written += 1
        print(f"{sid}: total={total} decision={result['decision']}"
              + (f" hard_fail={expected['expected_hard_fail']}" if expected["expected_hard_fail"] else ""))

    print(f"\nwrote {written} case(s) to {out}")
    if skipped:
        print(f"skipped {len(skipped)}:")
        for s in skipped:
            print(f"  - {s}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
