# Quant Factor Framework Map

Use this map when reproducing or debugging the Quant factor research framework. The scope is the data-to-factor-to-test-to-NAV workflow, not dashboards, AI apps, or pick tracking.

## Repository Anchors

- Environment file: `environment.yml`; preferred Conda environment name is `quant`.
- Data root: `core/config.py` reads `QUANT_DATA_ROOT`; without it, the repo falls back to platform defaults and then project-local `data`.
- Legacy path compatibility: `core/data/_io_utils.py` maps old `D:/DATA/...` fragments into the configured `DATA_ROOT`.
- Runtime outputs: use `logs/` for logs and `results/` or an explicit output directory for research artifacts.

## Data Flow

1. Set `QUANT_DATA_ROOT` to the local data folder on the target computer.
2. Use `core.config.DATA_ROOT` and `core.config.data_path()` for new code.
3. Use `core.data.DataManager.DataProvider` to load local CSV/Excel/Parquet-style data and normalize stock-code conventions.
4. Use `core.data.DataManager.UniverseManager` for dynamic stock-pool membership.
5. Feed aligned wide price and factor matrices into testing classes.

Important data expectations:

- Daily stock data is normally under `market/stock/daily/qfq` after path resolution.
- Name/code maps belong under `reference/stocks`.
- Historical index constituents belong under `reference/index_constituents`.
- Dynamic universe tests need historical files such as `000300_comp.csv`, `000905_comp.csv`, and `000852_comp.csv`.
- Current-only files such as `000300_current_comp.csv` do not replace historical `InDate`/`OutDate` constituent intervals.

## Core Modules

- `core/config.py`: project root, data root, and canonical data paths.
- `core/data/_io_utils.py`: legacy path resolution, encoding-tolerant CSV reads, and stock-code normalization.
- `core/data/DataManager.py`: `DataProvider` for data loading and `UniverseManager` for stock-pool membership masks.
- `core/engine/FactorTester.py`: wide-matrix factor layering tests, forward returns, group NAV, IC, ICIR, and plotting.
- `core/engine/SparseSignalTester.py`: sparse signal event tests and continuous NAV/performance summaries.
- `core/utils/NavAnalyzer.py`: NAV, annual return, volatility, Sharpe, drawdown, yearly stats, and plotting helpers.
- `core/utils/FactorVisualizer.py`: single-asset OHLCV plus factor visualization.
- `core/utils/PlotStyle.py`: Matplotlib font/style configuration, including Chinese display support.

## Factor Construction

- `factors/technical_factors.py` contains reusable technical factor families such as price, volume, volatility, and pattern-derived factors.
- `factors/combination.py` is the place to inspect for factor-combination utilities before adding another combination layer.
- Factor functions generally expect per-asset OHLCV data with lower-case columns such as `open`, `high`, `low`, `close`, and `volume`.
- Standard factor testing expects wide matrices indexed by dates and with stock codes as columns.

## Testing Workflow

For dense cross-sectional factors:

1. Build or load a wide `prices` matrix.
2. Build or load a wide `factors` matrix with the same date/code domain.
3. Optionally build a dynamic universe mask through `UniverseManager.build_membership_mask`.
4. Run `FactorTester.run_layering_test(prices, factors, interval_tag="D"|"W"|"M"|"<n>D", groups=5, universe=...)`.
5. Inspect returned `nav`, `group_rets`, `ic_series`, `ic_mean`, `ic_ir`, `r_wide`, and `f_rank`.
6. Plot group NAV/IC with `FactorTester` plotting methods when visual output is needed.

For sparse event signals:

1. Build a sparse signal `DataFrame` where non-null values are trigger points and factor values.
2. Align it with the wide price matrix and optional benchmark series.
3. Run `SparseSignalTester.run_backtest()`.
4. Use `print_performance_report()` and generated NAV summaries only after confirming the trigger set is non-empty.

## Portability Rules

- Prefer shared `core.config` and `core.data` helpers over hardcoded paths.
- Treat direct `D:/DATA` references in active code as compatibility debt unless they are intentionally inside `_io_utils.py` mapping tables or old specs.
- When a real-data check fails, first print `DATA_ROOT` and the exact resolved file path before changing code.
- Keep environment validation separate from market-data validation. A machine can pass framework smoke tests while still lacking large local market data.
