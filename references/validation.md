# Validation Guide

Use these commands from the Quant repository root unless a command explicitly passes `--repo`.

The installed skill path is normally:

```text
$HOME/.codex/skills/quant-factor-research
```

## Environment Setup

Create the preferred Conda environment:

```bash
conda env create -f environment.yml
```

If the environment already exists:

```bash
conda env update -n quant -f environment.yml --prune
```

If Conda defaults terms or channels block creation, use conda-forge explicitly and keep the package set aligned with `environment.yml` instead of inventing a second dependency file.

## Basic Import Check

```bash
conda run -n quant python - <<'PY'
from core.config import DATA_ROOT
from core.data.DataManager import DataProvider, UniverseManager
from core.engine.FactorTester import FactorTester
from core.engine.SparseSignalTester import SparseSignalTester
from core.utils.NavAnalyzer import NavAnalyzer
from factors.technical_factors import PriceFactors, VolumeFactors
print("DATA_ROOT=", DATA_ROOT)
print("imports=ok")
PY
```

If imports fail, fix dependencies or active code before diagnosing real data.

## Framework Smoke Test

Run the bundled smoke test. It does not require copied market data.

```bash
conda run -n quant python "$HOME/.codex/skills/quant-factor-research/scripts/quant_factor_smoke.py" --repo /path/to/Quant
```

Optional explicit output directory:

```bash
conda run -n quant python "$HOME/.codex/skills/quant-factor-research/scripts/quant_factor_smoke.py" --repo /path/to/Quant --output-dir /tmp/quant-factor-smoke
```

Passing this check means core imports, technical factor construction, wide factor testing, NAV/performance calculation, and local plotting configuration are functional on synthetic data. It does not prove local historical market data is complete.

## Real-Data Checks

Set the local data root first:

```bash
export QUANT_DATA_ROOT="$HOME/DATA"
conda run -n quant python - <<'PY'
from core.config import DATA_ROOT, DAILY_QFQ_ROOT, INDEX_CONSTITUENTS_DIR
print("DATA_ROOT=", DATA_ROOT)
print("DAILY_QFQ_ROOT=", DAILY_QFQ_ROOT, "exists=", DAILY_QFQ_ROOT.exists())
print("INDEX_CONSTITUENTS_DIR=", INDEX_CONSTITUENTS_DIR, "exists=", INDEX_CONSTITUENTS_DIR.exists())
PY
```

Check dynamic universe files:

```bash
conda run -n quant python - <<'PY'
from core.data.DataManager import UniverseManager
m = UniverseManager()
for universe in ["000300", "000905", "000852"]:
    try:
        df = m.get_constituents(universe)
        print(universe, "rows=", len(df), "range=", df["indate"].min(), df["outdate"].max())
    except Exception as exc:
        print(universe, "missing_or_invalid:", exc)
PY
```

When these checks fail, report the missing resolved path. Do not treat missing large local data as a framework bug.

## Minimal Real-Data Layering Probe

Only run this after confirming `QUANT_DATA_ROOT` points to a populated data folder.

```bash
conda run -n quant python - <<'PY'
from core.config import DAILY_QFQ_ROOT
from core.data.DataManager import DataProvider

provider = DataProvider()
print("base_path=", provider.base_path)
print("daily_qfq=", DAILY_QFQ_ROOT, "exists=", DAILY_QFQ_ROOT.exists())
PY
```

If a project-specific script is named by the user, inspect its current data-loading path and reuse `DataProvider` / `FactorTester` rather than adding a separate test harness.

## Acceptance Criteria

- `quick_validate.py` passes for the skill folder.
- The synthetic smoke script exits 0 without real market data.
- The skill can explain the factor workflow from data loading to NAV/performance output.
- Real historical backtests are only called reproducible when required data exists under `QUANT_DATA_ROOT`.
- Any real-data failure clearly identifies the missing path, malformed file, or unavailable external dependency.
