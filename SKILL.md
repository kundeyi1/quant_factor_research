---
name: quant-factor-research
description: "Reproduce, explain, validate, or debug the user's Quant factor-research workflow on another computer. Use when Codex must understand the current Quant factor analysis process end to end: environment setup, QUANT_DATA_ROOT, data loading and cleaning, factor construction, dense factor testing, sparse signal testing, NAV plotting, performance statistics, and separating framework failures from missing local market data."
---

# Quant Factor Research

## Mission

Make another agent understand and reproduce the user's factor analysis workflow, not the entire Quant repository. Keep scope on the factor-research path: data root configuration, data loading, factor construction, factor testing, NAV visualization, and performance statistics.

Do not expand into dashboards, AI Factor Lab, pick tracking, or unrelated strategy projects unless the user explicitly asks.

## Resource Routing

1. Confirm the repository root and current branch/worktree before changing anything.
2. Read `references/reproducible-workflow.md` first for the end-to-end factor analysis flow.
3. Read `references/data-contract.md` when validating data roots, path layout, matrix shape, stock-code format, or dynamic universes.
4. Read `references/module-map.md` when choosing which Quant modules to inspect or reuse.
5. Read `references/validation.md` when setting up a new computer or proving what layer works.
6. Run the synthetic smoke test before diagnosing real market data:

```bash
conda run -n quant python "$HOME/.codex/skills/quant-factor-research/scripts/quant_factor_smoke.py" --repo /path/to/Quant
```

If the synthetic smoke test passes but real-data checks fail, report the exact missing path, bad `QUANT_DATA_ROOT`, stale path convention, or missing external credential separately from framework health.

## Non-Negotiables

- Reuse existing `core/` and `factors/` modules before adding parallel implementations.
- Prefer `environment.yml` and Conda env `quant`.
- Configure data through `QUANT_DATA_ROOT` and shared `core.config` / `core.data` helpers.
- Treat hardcoded `D:/DATA` in active code as compatibility debt unless it is inside the path resolver.
- Use `logs/` for runtime logs and `results/` or an explicit temp/output directory for generated research artifacts.
- Do not claim a full historical backtest is reproducible until required market data and historical constituent files exist under `QUANT_DATA_ROOT`.
- For dynamic universes, require historical `*_comp.csv` files; current-only `*_current_comp.csv` files are audit snapshots, not historical membership data.
- Split validation results into: environment missing, framework import broken, synthetic factor path broken, real data missing, external data/API unavailable.

## Resources

- `scripts/quant_factor_smoke.py`: deterministic synthetic validation for imports, factor construction, `FactorTester`, and `NavAnalyzer`.
- `references/reproducible-workflow.md`: the user's factor analysis process as an executable mental model.
- `references/data-contract.md`: data layout, matrix contracts, and reproducibility boundaries.
- `references/module-map.md`: where the workflow lives in Quant.
- `references/validation.md`: exact environment and validation commands.
