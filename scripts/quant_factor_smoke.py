#!/usr/bin/env python3
"""Synthetic smoke test for the Quant factor research framework.

This script intentionally avoids real market data. It verifies that the target
repository can import core factor modules, construct simple technical factors,
run a wide-matrix FactorTester layering test, and compute NAV performance.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Any


def _default_repo() -> Path:
    return Path(__file__).resolve().parents[4]


def _json_safe(value: Any) -> Any:
    try:
        import numpy as np
        import pandas as pd
    except Exception:
        np = None
        pd = None

    if np is not None and isinstance(value, np.generic):
        return value.item()
    if pd is not None and isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def _fail(stage: str, exc: BaseException) -> int:
    print(f"[FAIL] {stage}: {exc}", file=sys.stderr)
    traceback.print_exc()
    return 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a synthetic Quant factor framework smoke test.")
    parser.add_argument("--repo", type=Path, default=_default_repo(), help="Path to the Quant repository root.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for smoke outputs. Defaults to a temporary directory.",
    )
    parser.add_argument("--seed", type=int, default=7, help="Random seed for deterministic synthetic data.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo = args.repo.expanduser().resolve()
    if not (repo / "core").is_dir() or not (repo / "factors").is_dir():
        print(f"[FAIL] repo does not look like Quant root: {repo}", file=sys.stderr)
        return 1

    output_dir = args.output_dir.expanduser().resolve() if args.output_dir else Path(tempfile.mkdtemp(prefix="quant-factor-smoke-"))
    output_dir.mkdir(parents=True, exist_ok=True)
    mpl_dir = output_dir / "matplotlib"
    cache_dir = output_dir / "cache"
    mpl_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault("MPLCONFIGDIR", str(mpl_dir))
    os.environ.setdefault("XDG_CACHE_HOME", str(cache_dir))
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))

    try:
        import numpy as np
        import pandas as pd
    except Exception as exc:
        return _fail("import numpy/pandas", exc)

    try:
        from core.config import DATA_ROOT
        from core.engine.FactorTester import FactorTester
        from core.utils.NavAnalyzer import NavAnalyzer
        from factors.technical_factors import PriceFactors, VolumeFactors
    except Exception as exc:
        return _fail("import Quant framework modules", exc)

    try:
        rng = np.random.default_rng(args.seed)
        dates = pd.bdate_range("2024-01-02", periods=180)
        codes = [f"{i:06d}" for i in range(1, 13)]

        daily_returns = pd.DataFrame(
            rng.normal(loc=0.0008, scale=0.018, size=(len(dates), len(codes))),
            index=dates,
            columns=codes,
        )
        prices = 100.0 * (1.0 + daily_returns).cumprod()

        factor_noise = pd.DataFrame(
            rng.normal(size=(len(dates), len(codes))),
            index=dates,
            columns=codes,
        )
        factors = daily_returns.rolling(10, min_periods=5).mean().shift(1) + 0.05 * factor_noise

        one_asset = pd.DataFrame(
            {
                "open": prices[codes[0]].shift(1).fillna(prices[codes[0]].iloc[0]),
                "high": prices[codes[0]] * 1.01,
                "low": prices[codes[0]] * 0.99,
                "close": prices[codes[0]],
                "volume": rng.integers(1_000_000, 5_000_000, size=len(dates)),
            },
            index=dates,
        )
        price_factor = PriceFactors.momentum_acceleration(one_asset)
        volume_factor = VolumeFactors.volume_ratio(one_asset)
        if price_factor.empty or volume_factor.empty:
            raise RuntimeError("technical factor construction returned empty output")
    except Exception as exc:
        return _fail("build synthetic data and factors", exc)

    try:
        tester = FactorTester(output_dir=str(output_dir / "factor_results"))
        result = tester.run_layering_test(prices, factors, interval_tag="5D", groups=5)
        nav = result["nav"].dropna(how="all")
        if nav.empty:
            raise RuntimeError("FactorTester returned empty NAV")
        nav_returns = nav["Group_5"].pct_change(fill_method=None).dropna()
        if nav_returns.empty:
            raise RuntimeError("Group_5 NAV returns are empty")
    except Exception as exc:
        return _fail("run FactorTester layering test", exc)

    try:
        analyzer = NavAnalyzer(nav_returns, name="SyntheticGroup5")
        performance = analyzer.compute_performance()
        required = {"annual_return", "volatility", "sharpe_ratio", "max_drawdown"}
        missing = required.difference(performance)
        if missing:
            raise RuntimeError(f"NavAnalyzer missing metrics: {sorted(missing)}")
    except Exception as exc:
        return _fail("compute NAV performance", exc)

    report = {
        "status": "ok",
        "repo": str(repo),
        "data_root_seen_by_core": str(DATA_ROOT),
        "output_dir": str(output_dir),
        "dates": {"start": dates[0], "end": dates[-1], "count": len(dates)},
        "asset_count": len(codes),
        "factor_tester": {
            "nav_shape": list(nav.shape),
            "ic_mean": result.get("ic_mean"),
            "ic_ir": result.get("ic_ir"),
        },
        "nav_performance": performance,
        "technical_factor_columns": {
            "price": list(price_factor.columns) if hasattr(price_factor, "columns") else ["series"],
            "volume": list(volume_factor.columns) if hasattr(volume_factor, "columns") else ["series"],
        },
    }
    report_path = output_dir / "smoke_report.json"
    report_path.write_text(json.dumps(_json_safe(report), ensure_ascii=False, indent=2), encoding="utf-8")

    print("[OK] Quant factor framework synthetic smoke test passed")
    print(f"[OK] report: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
