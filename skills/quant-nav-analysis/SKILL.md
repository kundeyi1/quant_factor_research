---
name: quant-nav-analysis
description: "Analyze and visualize factor-portfolio or strategy returns. Use when Codex must distinguish returns from NAV levels, reconstruct an economic return timeline, compound NAV, choose the correct annualization frequency, calculate annual return, volatility, standard Sharpe, maximum drawdown or Calmar ratio, design a NAV-plus-drawdown chart, or diagnose misleading performance statistics."
---

# Quant NAV Analysis

## Establish the return contract

Require decimal simple returns, ordered timestamps, a stated observation frequency, portfolio meaning, benchmark convention, and risk-free-rate convention. Confirm whether each observation represents a daily economic return, a non-overlapping multi-day return, or an irregular event return.

Do not pass percentage points or existing NAV levels through a returns interface. Do not treat missing data as zero automatically. Insert zero only when the strategy was genuinely flat or in cash for that economic period; keep unexplained data gaps visible.

## Build NAV

Start from an explicit baseline so the first loss contributes to drawdown:

```text
NAV[0] = 1
NAV[t] = NAV[t-1] * (1 + return[t])
```

Reject or investigate simple returns at or below `-1`, because they cannot be compounded into a valid positive NAV under this convention.

## Choose annualization deliberately

For regular non-overlapping observations, declare `periods_per_year`. Daily trading returns often use 252; an `h`-day non-overlapping layer test commonly uses `252 / h`. Use elapsed calendar time instead when observations are genuinely irregular.

For `n` regular observations:

```text
annual_return = (NAV[n] / NAV[0]) ** (periods_per_year / n) - 1
annual_volatility = std(period_returns) * sqrt(periods_per_year)
period_risk_free = (1 + annual_risk_free) ** (1 / periods_per_year) - 1
sharpe = mean(period_return - period_risk_free) / std(period_return) * sqrt(periods_per_year)
```

State the standard-deviation convention and do not call a return-over-volatility shortcut the standard Sharpe ratio.

## Measure drawdown

Prepend the initial `1.0` baseline when calculating the running peak:

```text
peak[t] = max(NAV[0:t])
drawdown[t] = NAV[t] / peak[t] - 1
max_drawdown = min(drawdown)
calmar = annual_return / abs(max_drawdown)
```

Report drawdown start, trough, recovery, and unrecovered status when they matter. Handle a zero maximum drawdown explicitly rather than dividing blindly.

## Design the visualization

Use aligned panels with NAV above and drawdown below. Label the portfolio, benchmark, return frequency, study period, and whether the series is raw, demeaned, long-short, or cost-adjusted. Avoid chart styling that obscures scale or makes incomparable series appear comparable.

Reuse the target project's plotting and reporting utilities when suitable. The Skill defines the statistical contract, not a required plotting library.

## Validate and interpret

- Recompute NAV from returns and reconcile the ending value.
- Check frequency, gaps, duplicate timestamps, and first-period drawdown manually.
- Compare reported metrics with a small hand-calculated example.
- Separate gross, net, benchmark-relative, and cross-sectionally demeaned returns.
- Do not annualize a sparse event-only list without reconstructing exposure through economic time.

Treat performance statistics as a description of the supplied return process. They do not repair lookahead, biased universes, incorrect fills, or missing costs from an earlier stage.

## Avoid common errors

- Annualizing five-day observations with 252 periods per year.
- Dropping zero-return holding periods and inflating annualized performance.
- Filling genuine data failures with zero.
- Ignoring a first-period loss because the initial baseline was omitted.
- Combining returns with different frequencies or economic meanings in one table.
