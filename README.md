# Quant Factor Research Skill

This repository contains a Codex skill for reproducing the user's Quant factor-research workflow on another computer.

The goal is narrow and practical: help an agent understand the current factor analysis process from data root setup through factor construction, factor testing, NAV visualization, and performance statistics. It is not a general Quant repository manual.

## What It Reproduces

The skill focuses on this workflow:

1. Configure the Python environment from `environment.yml`.
2. Point `QUANT_DATA_ROOT` at the local market-data folder.
3. Load and clean local data through `core.config` and `core.data`.
4. Build dense or sparse factor matrices from reusable factor code.
5. Run factor tests through `FactorTester` or `SparseSignalTester`.
6. Produce NAV, plots, IC metrics, and performance statistics.
7. Separate framework failures from missing local data.

Out of scope by default: dashboards, AI Factor Lab, pick tracker, and unrelated strategy applications.

## Installation

Clone this repository and install it as a Codex skill:

```bash
git clone https://github.com/kundeyi1/quant_factor_research.git ~/Dev/quant-factor-research
ln -s ~/Dev/quant-factor-research ~/.codex/skills/quant-factor-research
```

If the skill already exists, replace the old symlink:

```bash
rm ~/.codex/skills/quant-factor-research
ln -s ~/Dev/quant-factor-research ~/.codex/skills/quant-factor-research
```

## Validate the Skill

From any shell with the Quant Conda environment available:

```bash
conda run -n quant python ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py ~/Dev/quant-factor-research
```

Validate the factor framework on synthetic data:

```bash
conda run -n quant python ~/.codex/skills/quant-factor-research/scripts/quant_factor_smoke.py --repo /path/to/Quant
```

Passing the smoke test proves that core imports, technical factor construction, dense factor testing, and NAV performance calculation work without real market data.

## Repository Layout

```text
SKILL.md
agents/openai.yaml
references/
  reproducible-workflow.md
  data-contract.md
  module-map.md
  validation.md
scripts/
  quant_factor_smoke.py
```

## Update Workflow

After editing:

```bash
conda run -n quant python ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py ~/Dev/quant-factor-research
conda run -n quant python ~/Dev/quant-factor-research/scripts/quant_factor_smoke.py --repo /Users/chenpengyu/Dev/Quant
git status
git add .
git commit -m "Refine Quant factor research skill"
GIT_SSH_COMMAND='ssh -i ~/.ssh/id_ed25519_github_quant_factor_research -o IdentitiesOnly=yes' git push
```

## Important Boundary

This skill does not package market data. A machine can pass the synthetic smoke test and still fail real historical backtests if `QUANT_DATA_ROOT` is missing daily prices, technical factor files, or historical index constituent files.
