# Module Map

Use this map to decide where an agent should look before changing or reproducing factor-research behavior.

## Configuration And Paths

`core/config.py`

- Owns `PROJECT_ROOT`, `DATA_ROOT`, and canonical path constants.
- Reads `QUANT_DATA_ROOT`.
- Should be the first stop for path portability work.

`core/data/_io_utils.py`

- Resolves legacy and alternate data path fragments.
- Handles CSV encoding fallback.
- Canonicalizes stock codes.
- Is the compatibility layer for old `D:/DATA/...` conventions.

## Data Access

`core/data/DataManager.py`

- `DataProvider`: local data loading, wide table loading, OHLCV loading, price matrix construction.
- `UniverseManager`: dynamic stock-pool constituents and membership masks.
- `load_and_preprocess()`: common file preprocessing entry.
- `normalize_series()`: series normalization helper.

Use these before adding new local data readers.

## Factor Construction

`factors/technical_factors.py`

- `PriceFactors`
- `VolumeFactors`
- `TrendFactors`
- `VolatilityFactors`
- `CrowdingFactors`
- `Alpha101Factors`

`factors/combination.py`

- `FactorCombiner.equal_weight()`
- `FactorCombiner.ic_ir_weight()`
- `FactorCombiner.orthogonalize_factors()`
- Environment/trigger combination methods.

`core/utils/NumericalOperators.py`

- Rolling time-series operators.
- Cross-sectional rank and related factor primitives.

## Factor Testing

`core/engine/FactorTester.py`

- Dense wide-matrix factor tests.
- Aligns price and factor matrices.
- Computes forward returns.
- Applies optional dynamic universe membership.
- Produces group returns, group NAV, IC, ICIR, and diagnostic matrices.

`core/engine/SparseSignalTester.py`

- Sparse event/signal tests.
- Groups trigger events by signal value.
- Computes event-period returns.
- Builds continuous long and long-short daily NAV series.
- Exports group assignment details and performance summaries.

## NAV And Reports

`core/utils/NavAnalyzer.py`

- `NavAnalyzer`: daily-return NAV and performance metrics.
- `Visualizer`: NAV, drawdown, rolling return, and benchmark plots.
- `PerformanceReport`: full report utilities.

`core/utils/FactorVisualizer.py`

- Single-asset candlestick plus factor subplot visualization.

`core/utils/PlotStyle.py`

- Centralized Matplotlib style and Chinese font handling.

## Output Locations

Use:

- `results/factors` for dense factor outputs.
- `results/sparse_signal` for sparse signal outputs.
- `logs/` for runtime logs.
- explicit temporary directories for validation smoke tests.

Avoid:

- creating `.runtime/`
- writing validation artifacts into the repository unless the user asks.
