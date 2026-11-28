#!/usr/bin/env python3
"""Estimate Claude cost per phase, per story and per month for the SDLC plugins.

Usage:
  python3 tools/cost_estimate.py                       # defaults from cost-model.json
  python3 tools/cost_estimate.py --stories 60 --reviews 2 --failed-runs 50 --heal-share 0.1 \
      --defects 15 --eval-suites 4 [--markdown]

Prints three columns:
  measured   the costs measured on the small demo project
  real-low   measured x the low end of real_repo_multiplier (an ASSUMPTION)
  real-high  measured x the high end (an ASSUMPTION)
Replace the multipliers in tools/cost-model.json with numbers from your own pilot.
"""
import argparse
import json
from pathlib import Path

MODEL = json.loads((Path(__file__).with_name("cost-model.json")).read_text())
S = MODEL["steps"]
D = MODEL["defaults"]


def cost(step, which):
    s = S[step]
    m = {"measured": 1.0, "low": s["real_repo_multiplier"][0], "high": s["real_repo_multiplier"][1]}[which]
    return s["cost"] * m


def estimate(a, which):
    per_story = {
        "Plan": cost("intent", which) + cost("quality_gate", which),
        "Design": cost("spec", which) + cost("test_design", which) + cost("dor_check", which),
        "Build": cost("plan", which) + cost("implement", which) + cost("verify", which),
        "Review": a.reviews * cost("pr_review", which) + cost("dod_check", which),
    }
    monthly = {phase: v * a.stories for phase, v in per_story.items()}
    monthly["Pipeline"] = (a.failed_runs * cost("triage", which)
                           + a.failed_runs * a.heal_share * cost("self_heal", which)
                           + a.defects * cost("defect", which))
    monthly["Evals"] = a.eval_suites * D["eval_cases"] * D["eval_runs_per_case"] * cost("eval_case_run", which)
    return per_story, monthly


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--stories", type=int, default=D["stories_per_month"], help="stories through the full flow per month")
    p.add_argument("--reviews", type=float, default=D["pr_reviews_per_story"], help="PR review runs per story (each push re-reviews)")
    p.add_argument("--failed-runs", type=int, default=D["failed_pipeline_runs_per_month"], help="failed pipeline runs triaged per month")
    p.add_argument("--heal-share", type=float, default=D["self_heal_share_of_failed_runs"], help="share of failed runs that go to self-heal")
    p.add_argument("--defects", type=int, default=D["defects_per_month"], help="defects drafted per month")
    p.add_argument("--eval-suites", type=int, default=D["eval_suite_runs_per_month"], help="full eval-suite runs per month")
    p.add_argument("--markdown", action="store_true", help="print Markdown tables")
    a = p.parse_args()

    cols = ["measured", "low", "high"]
    res = {c: estimate(a, c) for c in cols}
    phases = ["Plan", "Design", "Build", "Review"]
    sep = " | " if a.markdown else "  "
    fmt = (lambda r: "| " + " | ".join(r) + " |") if a.markdown else (lambda r: sep.join(f"{x:>12}" if i else f"{x:<22}" for i, x in enumerate(r)))

    print(f"Inputs: {a.stories} stories/month, {a.reviews:g} reviews/story, {a.failed_runs} failed runs/month, "
          f"{a.heal_share:.0%} to self-heal, {a.defects} defects/month, {a.eval_suites} eval suites/month\n")
    print("Per story (USD)")
    print(fmt(["Phase", "measured", "real-low", "real-high"]))
    if a.markdown:
        print("|---|---:|---:|---:|")
    for ph in phases:
        print(fmt([ph] + [f"{res[c][0][ph]:.2f}" for c in cols]))
    print(fmt(["Total per story"] + [f"{sum(res[c][0].values()):.2f}" for c in cols]))
    print("\nPer month (USD)")
    print(fmt(["Phase", "measured", "real-low", "real-high"]))
    if a.markdown:
        print("|---|---:|---:|---:|")
    for ph in phases + ["Pipeline", "Evals"]:
        print(fmt([ph] + [f"{res[c][1][ph]:.0f}" for c in cols]))
    print(fmt(["Total per month"] + [f"{sum(res[c][1].values()):.0f}" for c in cols]))
    print("\nreal-low and real-high use ASSUMED multipliers for real codebases; replace them with pilot data.")


if __name__ == "__main__":
    main()
