# Layered Factor-Test Method

Use this reference to implement or audit a dense cross-sectional quantile test. Adapt names and storage to the target project; preserve the timing semantics.

## Contents

1. Time convention
2. Alignment and eligibility
3. Forward returns
4. Quantile portfolios
5. Rank IC and ICIR
6. Sampling and inference
7. Robustness and interpretation
8. Minimal pseudocode

## 1. Time convention

Define each timestamp explicitly:

- `t`: signal decision time;
- `l`: execution lag measured in observations;
- `h`: holding horizon measured in observations;
- `P`: a price series consistent with the adjustment and return convention.

Do not assume `l = 1` without describing the information and execution clock. Require `l > 0` for a close-derived signal executed after that close; other market designs may require a different rule.

## 2. Alignment and eligibility

Intersect dates and asset identifiers without filling unavailable factor values. At each `t`, build the eligible set from information known at `t`. Keep listing history, historical constituents, suspensions, tradability, and data availability conceptually separate so each filter can be audited.

Require enough valid assets to form the requested groups. Report coverage and group sizes rather than silently testing a changing tiny sample.

## 3. Forward returns

For asset `i`, evaluate:

```text
R[t,i](h,l) = P[t+l+h,i] / P[t+l,i] - 1
```

The denominator is the declared execution-start price and the numerator is the declared exit price. Verify the exact rows manually for several dates. Use total-return or adjusted prices consistently when dividends and corporate actions belong in the research claim.

Do not confuse factor availability lag with execution lag. The former controls what the factor may know; the latter controls when the portfolio can trade.

## 4. Quantile portfolios

Rank factor values cross-sectionally within the eligible set. Assign approximately equal-count groups with a deterministic tie policy. Declare whether higher values are expected to outperform and preserve that direction from the hypothesis.

Calculate each group return with an explicit weighting rule, such as equal weight or point-in-time market-cap weight. Report raw group returns. Cross-sectional demeaning may help isolate relative performance, but label it as a diagnostic transformation rather than an investable portfolio return.

Define the factor spread consistently:

```text
spread[t] = expected-good group[t] - expected-bad group[t]
```

Inspect group ordering across the entire ladder; a positive spread alone does not establish monotonicity.

## 5. Rank IC and ICIR

Calculate per-date Spearman correlation using paired valid observations:

```text
IC[t] = corr(rank(factor[t]), rank(R[t](h,l)))
```

Require a meaningful cross-section with variation in both ranks. Report IC mean, dispersion, positive-rate, sample count, and subperiod stability.

For non-overlapping observations, a conventional annualized diagnostic is:

```text
ICIR = mean(IC) / std(IC) * sqrt(periods_per_year)
periods_per_year = trading_periods_per_year / h
```

State the convention. Do not treat ICIR as an investable Sharpe ratio.

## 6. Sampling and inference

Use sample dates spaced by `h` for a transparent non-overlapping baseline. This reduces observations but simplifies frequency and dependence assumptions.

If testing every date creates overlapping forward windows, retain the richer series only with serial-correlation-aware inference, such as an appropriate HAC estimator or block bootstrap. Do not multiply the overlapping observation count into false confidence.

## 7. Robustness and interpretation

Test nearby lookbacks, horizons, group counts, subperiods, and reasonable universes without turning the search into uncontrolled data mining. Preserve a final untouched period when choices are tuned.

Review coverage, turnover, concentration, sector or size exposure, capacity, and sensitivity to costs. A useful research result can still be non-investable. State whether the output is a relative factor diagnostic, a hypothetical portfolio, or a trade-level simulation.

## 8. Minimal pseudocode

```text
for t in non_overlapping_signal_dates:
    eligible = point_in_time_universe[t]
    x = factor[t, eligible].drop_missing()
    r = price[t+l+h, eligible] / price[t+l, eligible] - 1
    paired = align_valid(x, r)
    groups = quantile_rank(paired.factor, deterministic_ties=True)
    group_return[t] = aggregate(paired.return, groups, declared_weights)
    rank_ic[t] = spearman(paired.factor, paired.return)

validate_timestamps_coverage_and_group_counts()
evaluate_monotonicity_ic_stability_turnover_and_holdout()
```
