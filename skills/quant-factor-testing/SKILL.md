---
name: quant-factor-testing
description: "Construct and evaluate point-in-time cross-sectional factors. Use when Codex must define a factor hypothesis, build a dense factor matrix, apply availability lags or cross-sectional transforms, detect lookahead, calculate execution-lagged forward returns, form quantile portfolios, measure Spearman Rank IC or ICIR, assess monotonicity and robustness, or distinguish a factor diagnostic from a production backtest."
---

# Quant Factor Testing

## Define the hypothesis first

State the economic rationale, raw inputs, formula, lookback, expected direction, rebalance frequency, eligible universe, and intended execution timing before inspecting future performance. Separate choices made before the test from choices changed after seeing results.

Use the target project's existing factor operators and test engine when their timing and output contracts are auditable. Do not recreate a parallel framework merely to match this Skill.

## Establish the input contract

Require:

- a date-by-asset price or total-return matrix with unique ordered axes;
- a point-in-time eligibility mask when universe membership changes;
- the source timestamp and actual availability timestamp of every factor input;
- explicit signal, execution, holding-horizon, weighting, and return-price conventions.

Keep missing factor values as unavailable. Do not replace warm-up periods with zero.

## Construct point-in-time values

For every signal date, use only inputs available by that decision time. Apply any winsorization, ranking, neutralization, or standardization cross-sectionally on that date and within the eligible universe. Fit learned transforms on training data only.

Choose the availability lag from the information clock rather than applying a universal shift mechanically. For example, a close-derived signal intended for a later session normally cannot be executed at the same close that completed the signal.

Verify causality by perturbing data strictly after a test date and confirming that earlier factor values do not change. Trace the latest source timestamp used by representative factor observations.

## Run the layered diagnostic

Read [layering-method.md](references/layering-method.md) before implementing or reviewing forward-return alignment, quantile assignment, Rank IC, overlapping windows, or annualization.

As a baseline:

1. Align factor, price, calendar, and point-in-time universe data without backfilling eligibility.
2. Calculate forward returns from the declared execution time over the declared horizon.
3. Rank available factor values cross-sectionally and assign sufficiently populated quantile groups.
4. Calculate group returns under a declared weighting rule and the predeclared high-minus-low direction.
5. Calculate per-date Spearman Rank IC on the same eligible observations.
6. Evaluate coverage, IC stability, group monotonicity, turnover, subperiods, universes, and parameter sensitivity.

Prefer non-overlapping observations for a simple baseline. If observations overlap, use inference that accounts for serial dependence and do not report an overstated effective sample size.

## Validate before interpreting

- Confirm exact signal, execution-start, and return-end timestamps on sample rows.
- Confirm that changing column order or ties does not change results unexpectedly.
- Report factor coverage and group counts by date.
- Confirm that the historical universe and tradability filters use only contemporaneous information.
- Keep validation, test, and final holdout periods separate where parameter selection occurs.
- Apply realistic costs and trading constraints before making implementability claims.

## Interpret conservatively

Prioritize stable Rank IC, group ordering, robustness, and plausible turnover over a single cumulative-return number. Do not flip factor direction using the full sample and reuse that sample as confirmation. Diagnose sign reversals instead.

Describe the result as a factor diagnostic unless the implementation models transaction costs, limits, suspensions, fills, liquidity, capacity, and portfolio construction. Hand the declared return series and its true frequency to `quant-nav-analysis`.

## Avoid common errors

- Using the closing price both to finish a signal and to assume an impossible same-close fill.
- Applying a current universe or current fundamentals backward through history.
- Standardizing through time with statistics estimated from future dates.
- Annualizing multi-day observations as if there were 252 independent observations per year.
- Treating missing factor values as neutral signals.
