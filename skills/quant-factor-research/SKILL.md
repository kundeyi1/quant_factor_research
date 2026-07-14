---
name: quant-factor-research
description: "Coordinate a quantitative factor-research task across multiple stages. Use when Codex must handle two or more of market-data acquisition, OHLCV cleaning, point-in-time factor construction, layered factor testing, or NAV analysis; use it also when an end-to-end study is failing but the faulty stage is not yet known. For a clearly isolated stage, use the corresponding specialized quant-* skill instead."
---

# Quant Factor Research

## Set the boundary

Teach and coordinate the research process inside the target project. Do not impose a bundled framework, fixed folder layout, data vendor, or backtest library.

Inspect the target repository and available artifacts before proposing implementation. Reuse suitable data access, shared utilities, backtest engines, configuration, and plotting code already present there. Treat absent local data as an explicit constraint rather than inventing a hidden dependency or silently substituting synthetic observations.

## Route only the necessary work

| Need | Skill |
|---|---|
| Select a source, universe, frequency, adjustment, or raw schema | `quant-data-acquisition` |
| Normalize OHLCV, audit losses, or create research matrices | `quant-data-cleaning` |
| Construct a factor, verify timing, run quantile layers, or calculate Rank IC | `quant-factor-testing` |
| Build NAV, annualize results, measure drawdown, or design the chart | `quant-nav-analysis` |

Skip stages whose validated outputs already exist. For a multi-stage request, define each handoff explicitly and load only the relevant specialized Skills.

## Coordinate the study

1. State the research question, economic hypothesis, expected factor direction, target market, universe, frequency, and evaluation period.
2. Inventory the available raw data, cleaned data, factor values, returns, and target-project modules.
3. Define point-in-time contracts between the stages before writing or changing code.
4. Implement only the missing stages using the target project's conventions.
5. Validate timing and data integrity before interpreting performance.
6. Report assumptions, evidence, limitations, and the exact boundary between verified behavior and unverified market claims.

## Preserve cross-stage contracts

- Represent raw OHLCV as a long table keyed by observation time and asset identifier, with source and adjustment metadata.
- Represent prices and dense factors as date-by-asset matrices with unique ordered axes and missing values preserved.
- Carry factor availability time, signal time, execution time, return horizon, weighting, and universe membership as explicit assumptions.
- Pass decimal simple returns plus their true observation frequency into NAV analysis; never pass NAV levels through a returns interface.

## Apply guardrails

- Use information and historical universe membership available at the decision time.
- Separate source/network failure, cleaning loss, factor sparsity, backtest alignment, and performance interpretation when diagnosing a failure.
- Describe a layered factor test as a research diagnostic unless costs, tradability, fills, limits, suspensions, turnover, and capacity are modeled.
- Do not select factor direction or parameters on the full sample and report the same sample as independent evidence.
- Prefer a small, auditable implementation adapted to the target project over recreating this Skill bundle as application code.
