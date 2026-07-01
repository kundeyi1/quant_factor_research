# Data Contract

This file defines the minimum data assumptions another agent needs to reproduce the factor workflow.

## Data Root

`QUANT_DATA_ROOT` is the portability switch:

```bash
export QUANT_DATA_ROOT="$HOME/DATA"
```

`core/config.py` resolves:

- `DATA_ROOT`
- `DAILY_QFQ_ROOT`
- `STOCK_CODES_CACHE`
- `STOCK_NAME_MAP_PATH`
- `ALL_STOCK_DATA_FILE`
- `TIMING_DIR`
- `SPARSE_SIGNAL_DIR`
- `FACTORS_DIR`
- `INDEX_CONSTITUENTS_DIR`
- `MARKET_VALUE_DIR`
- `ALPHA158_DIR`
- `BARRA_FACTORS_DIR`

The current data root layout is content-first:

```text
market/
fundamental/
reference/
factors/
timing/
signals/
patterns/
qlib/
projects/
work/
archive/
_catalog/
```

## Common Required Paths

Daily adjusted stock data:

```text
market/stock/daily/qfq/
```

All-stock long OHLCV file:

```text
market/stock/all_stock_data_ts_20140102_20251231.csv
```

Stock universe/name maps:

```text
reference/stock_universe/a_stock_codes.txt
reference/stock_universe/stock_name_map.csv
```

Historical index constituents:

```text
reference/index_constituents/000300_comp.csv
reference/index_constituents/000905_comp.csv
reference/index_constituents/000852_comp.csv
```

Technical factors:

```text
factors/technical/
```

Sparse signals:

```text
signals/gx_pit_mom/
```

## Matrix Contracts

Dense price matrix:

```text
index: DatetimeIndex
columns: six-digit stock codes
values: close prices or comparable price series
```

Dense factor matrix:

```text
index: DatetimeIndex
columns: six-digit stock codes
values: factor values
```

Sparse signal matrix:

```text
index: DatetimeIndex
columns: six-digit stock codes
values: non-null trigger values; null means no signal
```

Single-asset OHLCV frame for factor construction:

```text
index: DatetimeIndex
columns: open, high, low, close, volume
```

Universe constituent file:

```text
columns: code, indate, outdate
optional: index_code, index_name, sec_name
```

Column aliases in Chinese or vendor format can be normalized by `UniverseManager.normalize_constituents()`, but `code` and `indate` must be recoverable.

## Reproducibility Boundaries

Passing synthetic validation means the framework works without market data.

Passing real-data validation requires:

- local `QUANT_DATA_ROOT`
- daily stock price data
- factor inputs, if testing saved factors
- historical constituent files for dynamic universes
- network/API access only when intentionally refreshing data

Current-only files such as `000300_current_comp.csv` do not provide historical membership intervals and should not be treated as full backtest inputs.
