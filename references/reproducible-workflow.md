# Reproducible Factor Research Workflow

Use this file first. It describes the user's current Quant factor analysis process as a reproducible sequence for another agent.

## 0. Start From The Real Checkout

Always identify the actual Quant repository before acting:

```bash
pwd
git status --short --branch
```

The expected repository contains:

- `environment.yml`
- `core/`
- `factors/`
- `projects/`

Stay centered on `core/` and `factors/` unless the user names a strategy project.

## 1. Recreate The Runtime

Use the repository environment, not an inferred dependency list:

```bash
conda env create -f environment.yml
```

If `quant` already exists:

```bash
conda env update -n quant -f environment.yml --prune
```

Use `conda run -n quant ...` for validation. Avoid repeated wheel builds unless a concrete dependency failure demands it.

## 2. Configure The Data Root

Set `QUANT_DATA_ROOT` to the local data folder:

```bash
export QUANT_DATA_ROOT="$HOME/DATA"
```

The Quant code should read data through:

- `core.config.DATA_ROOT`
- `core.config.data_path()`
- `core.data._io_utils.resolve_data_path()`
- `core.data.DataManager.DataProvider`
- `core.data.DataManager.UniverseManager`

Do not add new hardcoded path conventions. If old `D:/DATA/...` strings appear in active code, route them through the shared resolver or treat them as compatibility debt.

## 3. Load And Clean Data

Use `DataProvider` for data access:

- `load_stock_ohlcv_from_daily_parquet()` for per-stock daily parquet data.
- `load_stock_ohlcv_long()` for long OHLCV data.
- `load_wide_matrix()` and `get_wide_table()` for date-indexed matrices.
- `build_price_matrices()` to convert long OHLCV data into wide matrices.

Expected normalized stock code format is six digits such as `000001`.

For dynamic stock pools, use `UniverseManager`:

- `get_constituents(universe_id)`
- `get_members(universe_id, target_date)`
- `build_membership_mask(universe_id, dates, codes)`

Historical universe tests require full historical constituent intervals. A current-only snapshot is not enough.

## 4. Build Factors

Prefer existing reusable factor code:

- `factors/technical_factors.py` for price, volume, trend, volatility, crowding, and Alpha-style factors.
- `factors/combination.py` for equal weight, IC/IR weight, orthogonalization, and environment/trigger combinations.
- `core.utils.NumericalOperators` for rolling, cross-sectional, and time-series primitives.

Most factor functions consume a single-asset OHLCV `DataFrame` with lowercase columns:

```text
open, high, low, close, volume
```

Dense factor testing expects a wide matrix:

```text
index = dates
columns = stock codes
values = factor values
```

Sparse signal testing expects the same wide shape, but non-null cells are trigger events.

## 5. Test Dense Cross-Sectional Factors

Use `core.engine.FactorTester.FactorTester`.

Minimal pattern:

```python
from core.engine.FactorTester import FactorTester

tester = FactorTester(output_dir="results/factors")
result = tester.run_layering_test(
    prices=close_wide,
    factors=factor_wide,
    interval_tag="5D",
    groups=5,
    universe="000300",  # optional
)
```

Read these outputs first:

- `result["nav"]`: group NAV curves.
- `result["group_rets"]`: sampled group returns.
- `result["ic_series"]`: IC by date.
- `result["ic_mean"]`, `result["ic_ir"]`: aggregate IC metrics.
- `result["r_wide"]`, `result["f_rank"]`: aligned return and factor rank matrices for diagnostics.

Then plot if needed:

- `plot_group_return()`
- `plot_group_return_ic()`
- `plot_ic_analysis()`

## 6. Test Sparse Signals

Use `core.engine.SparseSignalTester.SparseSignalTester` when the signal only fires on some dates/assets.

Minimal pattern:

```python
from core.engine.SparseSignalTester import SparseSignalTester

tester = SparseSignalTester(
    signal_series=signal_wide,
    price_df=close_wide,
    benchmark_series=benchmark_close,  # optional
    period=20,
    n_groups=5,
    output_dir="results/sparse_signal",
)
group_results = tester.run_backtest()
tester.print_performance_report()
```

Important interpretation rule: sparse strategy performance should be evaluated on a full daily timeline with zero-return non-holding days. Do not annualize event points as if every event were a daily observation.

## 7. Analyze NAV And Performance

Use `core.utils.NavAnalyzer.NavAnalyzer` for daily returns:

```python
from core.utils.NavAnalyzer import NavAnalyzer

analyzer = NavAnalyzer(daily_returns, name="factor_strategy")
stats = analyzer.compute_performance()
```

Core metrics:

- annual return
- volatility
- Sharpe ratio
- max drawdown

Use `Visualizer` and `PerformanceReport` from `NavAnalyzer.py` when the task calls for NAV plots, drawdown plots, rolling returns, or comparison reports.

## 8. Report Reproducibility Honestly

Separate these cases:

- Environment broken: Conda/import checks fail.
- Framework broken: synthetic smoke test fails.
- Real data missing: synthetic smoke passes but `QUANT_DATA_ROOT` files are absent.
- Historical universe missing: daily data exists but `*_comp.csv` files are missing or current-only.
- External unavailable: AkShare, mootdx, Baostock, API keys, or network calls fail.

Do not call real-data reproducibility complete until the target computer has the required local data.
