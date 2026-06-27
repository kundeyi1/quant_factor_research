---
name: quant-factor-research
description: Reproduce, validate, port, or debug the Quant factor research framework on another computer. Use when Codex needs to set up the Quant Conda environment, configure QUANT_DATA_ROOT, verify core data/factor/backtest/performance APIs, run synthetic or real-data smoke checks, or explain how the core factor workflow reads and cleans data, builds factors, tests factors, plots NAV, and computes performance.
---

# Quant Factor Research

## Overview

Use this skill to bring up the Quant factor research framework on a machine and prove which layer works: Python environment, framework imports, synthetic factor testing, or real-data validation. Keep scope centered on `core/`, `factors/`, and the factor research flow; do not expand into dashboards, AI Factor Lab, pick tracker, or every project script unless the user explicitly asks.

## Workflow

1. Confirm the repository root and current branch/worktree before changing anything.
2. Read `references/framework-map.md` when you need the module map, data-root conventions, or the end-to-end factor workflow.
3. Read `references/validation.md` when you need exact setup, smoke-test, or real-data validation commands.
4. Prefer `environment.yml` and Conda env `quant` for setup. Avoid rebuilding wheels unless there is a specific dependency failure that requires it.
5. Configure data through `QUANT_DATA_ROOT` and shared `core.config`/`core.data` helpers. Treat hardcoded `D:/DATA` references as legacy compatibility or a bug to route through shared path resolution.
6. Run the synthetic smoke test before diagnosing real market data:

```bash
conda run -n quant python "$HOME/.codex/skills/quant-factor-research/scripts/quant_factor_smoke.py" --repo /path/to/Quant
```

If the synthetic smoke test passes but real checks fail, report the missing data file, bad `QUANT_DATA_ROOT`, stale path convention, or missing API/network credential separately from framework health.

## Operating Rules

- Reuse existing `core/` modules before adding parallel implementations.
- Use `logs/` for runtime logs and `results/` or an explicit temp/output directory for generated research artifacts.
- Do not claim a full historical backtest is reproducible until required market data and historical constituent files exist under `QUANT_DATA_ROOT`.
- For dynamic universes, require historical `*_comp.csv` files. Current-only `*_current_comp.csv` snapshots are audit aids, not historical membership data.
- When validating on a new computer, distinguish these outcomes clearly: environment missing, framework import broken, synthetic factor path broken, real data missing, external data/API unavailable.

## Resources

- `scripts/quant_factor_smoke.py`: deterministic synthetic validation for imports, factor construction, `FactorTester`, and `NavAnalyzer`.
- `references/framework-map.md`: core module and data-flow map.
- `references/validation.md`: exact environment and validation commands.
