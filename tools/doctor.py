#!/usr/bin/env python3
"""Check that this repo's plugins are intact and, optionally, that a project is wired up.

Usage: doctor.py [--project DIR]

Plugin checks (this repo):
  - marketplace.json lists plugins whose folders and plugin.json exist
  - every SKILL.md has front matter whose name matches its folder, and a description
  - every JSON file under shared/ parses
  - every file gates.json points to exists (rubrics, checklists, team checklists)
  - every Python script compiles
Project checks (--project DIR, the repo where Claude Code runs the workflow):
  - .claude/settings.json has a PreToolUse hook running guard_edits.py, and that file exists
  - fix mode and the assertion-edit override are reported if they are switched on
  - .claude/protected-paths is reported if present
Environment: Python version, and whether `claude` is on PATH.

Prints one line per check (ok / warn / FAIL). Exit 0 = no FAIL, 1 = at least one FAIL.
Standard library only; reads files and changes nothing.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Report:
    def __init__(self):
        self.fails = 0

    def ok(self, msg):
        print(f"  ok    {msg}")

    def warn(self, msg):
        print(f"  warn  {msg}")

    def fail(self, msg):
        self.fails += 1
        print(f"  FAIL  {msg}")


def load(path, r):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        r.fail(f"{path}: {e}")
        return None


def front_matter(text):
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    fields = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    return fields


def check_environment(r):
    print("environment")
    if sys.version_info >= (3, 9):
        r.ok(f"python {sys.version.split()[0]}")
    else:
        r.fail(f"python {sys.version.split()[0]}: the scripts need 3.9 or newer")
    if shutil.which("claude"):
        r.ok("claude is on PATH")
    else:
        r.warn("claude is not on PATH (only needed for evals and headless runs)")


def check_plugins(r):
    print("plugins")
    market = load(ROOT / ".claude-plugin" / "marketplace.json", r)
    plugins = []
    for p in (market or {}).get("plugins", []):
        d = (ROOT / p["source"]).resolve()
        manifest = d / ".claude-plugin" / "plugin.json"
        if not manifest.exists():
            r.fail(f"{p['name']}: {manifest.relative_to(ROOT)} missing")
            continue
        m = load(manifest, r)
        if m is None:
            continue
        if m.get("name") != p["name"]:
            r.fail(f"{p['name']}: plugin.json name is '{m.get('name')}'")
        else:
            r.ok(f"{p['name']}: manifest")
        plugins.append(d)

    for d in plugins:
        for skill in sorted((d / "skills").glob("*/SKILL.md")):
            fm = front_matter(skill.read_text(encoding="utf-8"))
            rel = skill.relative_to(ROOT)
            if fm.get("name") != skill.parent.name:
                r.fail(f"{rel}: name '{fm.get('name')}' does not match folder")
            elif not fm.get("description"):
                r.fail(f"{rel}: no description")
        n = len(list((d / "skills").glob("*/SKILL.md")))
        r.ok(f"{d.name}: {n} skill(s) checked")

        bad = 0
        for js in sorted((d / "shared").rglob("*.json")) if (d / "shared").exists() else []:
            bad += load(js, r) is None
        if (d / "shared").exists() and not bad:
            r.ok(f"{d.name}: shared JSON parses")

        for py in sorted(d.rglob("*.py")):
            try:
                compile(py.read_text(encoding="utf-8"), str(py), "exec")
            except SyntaxError as e:
                r.fail(f"{py.relative_to(ROOT)}:{e.lineno}: {e.msg}")
        r.ok(f"{d.name}: scripts compile")

    gates_path = ROOT / "qe-workflow" / "shared" / "config" / "gates.json"
    if gates_path.exists():
        gates = load(gates_path, r) or {}
        refs = []
        for section in gates.values():
            for key in ("rubric_file", "checklist_file"):
                if key in section:
                    refs.append(section[key])
            refs.extend(section.get("teams", {}).values())
        missing = [f for f in refs if not (ROOT / "qe-workflow" / f).exists()]
        for f in missing:
            r.fail(f"gates.json points to {f}, which does not exist")
        if not missing:
            r.ok(f"gates.json: {len(refs)} referenced file(s) exist")


def check_project(r, project):
    print(f"project {project}")
    if not project.is_dir():
        r.fail("not a directory")
        return
    settings_path = project / ".claude" / "settings.json"
    if not settings_path.exists():
        r.fail(".claude/settings.json missing: the edit guard hook is not installed "
               "(see dev-workflow/README.md)")
        return
    settings = load(settings_path, r)
    if settings is None:
        return
    commands = [h.get("command", "")
                for entry in settings.get("hooks", {}).get("PreToolUse", [])
                for h in entry.get("hooks", [])]
    guard = [c for c in commands if "guard_edits.py" in c]
    if not guard:
        r.fail("no PreToolUse hook runs guard_edits.py: nothing stops an edit that weakens a test")
    else:
        for c in guard:
            script = next((t for t in c.split() if t.endswith("guard_edits.py")), "")
            if script and not script.startswith("$") and not Path(script).exists():
                r.fail(f"hook points to {script}, which does not exist")
            else:
                r.ok(f"edit guard hook: {c}")
    if (project / ".claude" / "fix-mode").exists():
        r.warn(".claude/fix-mode is on: every test edit is blocked (remove it when the fix is done)")
    if (project / ".claude" / "allow-assertion-edits").exists():
        r.warn(".claude/allow-assertion-edits is on: assertion edits are allowed "
               "(remove it once the spec change is done)")
    pp = project / ".claude" / "protected-paths"
    if pp.exists():
        globs = [line for line in pp.read_text().splitlines()
                 if line.split("#")[0].strip()]
        r.ok(f".claude/protected-paths: {len(globs)} glob(s)")


def main(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--project")
    try:
        opts = ap.parse_args(argv)
    except SystemExit:
        print(__doc__)
        return 2
    r = Report()
    check_environment(r)
    check_plugins(r)
    if opts.project:
        check_project(r, Path(opts.project).resolve())
    print(f"{'FAIL' if r.fails else 'ok'}: {r.fails} failure(s)")
    return 1 if r.fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
