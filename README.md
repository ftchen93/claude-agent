# claude-agent
To learn and build claude agent

## Contents

- [`qe-workflow/`](qe-workflow/README.md): Claude Code plugin with Quality Engineering
  skills for the SDLC: user story quality gate, Definition of Ready, test case generation,
  automation feasibility and scripting, test run triage, pipeline self-heal, defect raising
  and Definition of Done.
- [`docs/qe-skills-design-review.md`](docs/qe-skills-design-review.md): design review of the QE-workflow-as-skills approach.
- [`docs/qe-gap-analysis-and-revised-flow.md`](docs/qe-gap-analysis-and-revised-flow.md): gap analysis of the QE workflow against the playbook, with a revised flow, change backlog, metrics and rollout.
- [`docs/agent-concepts-mapping.md`](docs/agent-concepts-mapping.md): how skills, agents and plugins map to classic agent development concepts (prompting, context, RAG, tools, memory, orchestration).
- [`docs/comparison-safety-and-adoption.md`](docs/comparison-safety-and-adoption.md): how to compare with a company implementation safely, and how far to adopt the AI-native SDLC.
- [`docs/explaining-the-idea.md`](docs/explaining-the-idea.md): how to explain the idea to
  technical and non-technical colleagues, and how to retell your own demo.
- [`docs/references/ai-native-sdlc-playbook.md`](docs/references/ai-native-sdlc-playbook.md): reference notes on Anthropic's *AI-native SDLC playbook*, with a map to `qe-workflow`.
- [`dev-workflow/`](dev-workflow/README.md): Claude Code plugin with the development-side
  SDLC skills that pair with `qe-workflow`: intent capture, requirements and design spec,
  implementation plan with test Proof, build with tests, agentic PR review, an edit-guard
  hook, and CI examples.
- [`demo/`](demo/README.md): a small checkout project, a script that runs all ten stages
  headlessly on a new feature, a walkthrough, and the outputs of a full reference run ($4.86).
- [`qe-workflow/evals/calibration/`](qe-workflow/evals/calibration/README.md): 25 invented
  stories for a QE to score, which turn the scores into calibrated eval cases.
- For comparing with another implementation:
  [`docs/company-comparison-guide.md`](docs/company-comparison-guide.md) (step-by-step guide),
  [`docs/comparison-prompt.md`](docs/comparison-prompt.md) (the prompt to use),
  [`docs/comparison-template.md`](docs/comparison-template.md),
  [`docs/lessons-learned.md`](docs/lessons-learned.md) and
  [`docs/cost-estimate.md`](docs/cost-estimate.md) (cost per phase; recalculate with
  `tools/cost_estimate.py`).
- `tools/doctor.py`: checks that the plugins are intact and, with `--project <dir>`, that a
  project has the edit-guard hook wired up. Reads only.
- `tools/claude_run.py`: runs one headless `claude -p` step with a budget cap, `dontAsk`
  permissions and stdin closed, and appends its cost to a ledger (`--summary <dir>` totals it).
  Use it from scripts and CI instead of calling `claude -p` directly.
- `tests/`: unit tests for every deterministic script, run by `.github/workflows/plugin-ci.yml`.
- `.claude-plugin/marketplace.json`: makes this repo installable as a plugin marketplace
  (both plugins).

All examples (stories, IDs, names, systems) are invented. Nothing here describes a real
company.
