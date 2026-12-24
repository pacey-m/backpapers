"""Write results/*.json from the finished backtests (the format is docs/RESULTS_FORMAT.md).

The runs come from engine/library.py. ``not_replicable`` strategies get stub files. If you change
any output field, update docs/RESULTS_FORMAT.md and site/src/lib/data.ts too.

Crypto strategies (24/7 calendar) keep their own daily series, are annualised
with 365 days and compared with config.CRYPTO_BENCHMARK_ID (bitcoin buy and
hold); forex strategies (weekdays) with 260 days and config.FOREX_BENCHMARK_ID
(the dollar basket). Wherever strategies are put side by side on one date axis
(correlation, returns.json for the portfolio page, the factor regression), their
returns are compounded into NYSE sessions first (metrics.to_sessions).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from engine import backtest as bt
from engine import calendar as cal
from engine import config, costs, ledger, library, metrics
from engine.data import MarketData
from engine.library import StrategyRun

INDEX_PAPER_KEYS = ["title", "authors", "year", "journal", "url"]
INDEX_BACKTEST_KEYS = ["cagr", "vol", "sharpe", "max_drawdown", "total_return"]

def benchmark_for(run: StrategyRun, runs: list[StrategyRun]) -> StrategyRun | None:
    """The benchmark run a strategy is compared with: S&P 500 (NYSE), bitcoin (crypto) or the dollar basket (forex)."""
    bid = config.CALENDARS[run.calendar]["benchmark_id"]
    return next((r for r in runs if r.id == bid), None)


def on_sessions(result: bt.BacktestResult, r: pd.Series, sessions: pd.DatetimeIndex) -> pd.Series:
    """A daily return series of ``result`` on NYSE ``sessions`` (crypto days compounded into them)."""
    same = result.calendar in (cal.NYSE, cal.FUTURES)    # futures sessions are NYSE sessions
    return r.reindex(sessions) if same else metrics.to_sessions(r, sessions)


# --------------------------------------------------------------------------- #
# JSON helpers
# --------------------------------------------------------------------------- #
def tidy(obj):
    """Recursively make ``obj`` strict-JSON-safe: NaN/inf -> None, numpy -> python,
    floats rounded to 6 significant digits."""
    if isinstance(obj, dict):
        return {str(k): tidy(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [tidy(v) for v in obj]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        x = float(obj)
        return float(f"{x:.6g}") if math.isfinite(x) else None
    if isinstance(obj, pd.Timestamp):
        return f"{obj:%Y-%m-%d}"
    return obj


def write_json(path: Path, obj, indent: int | None = None) -> None:
    """Write strict JSON (allow_nan=False) with LF line endings."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(tidy(obj), allow_nan=False, indent=indent, ensure_ascii=False,
                      separators=None if indent else (",", ":"))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")


def _dates(index) -> list[str]:
    return [f"{d:%Y-%m-%d}" for d in index]


# --------------------------------------------------------------------------- #
# per-strategy blocks
# --------------------------------------------------------------------------- #
def backtest_block(run: StrategyRun, market: MarketData, bench: StrategyRun | None,
                   trial_sharpes: list[float] | None) -> tuple[dict, dict]:
    """(backtest block, stats) for a run with a result. ``bench`` is its benchmark (see benchmark_for)."""
    res = run.result
    r = res.returns
    p = res.periods_per_year
    is_bench = bench is not None and run.id == bench.id
    b = bench.result.returns.reindex(r.index) if bench is not None and bench.ok else None
    stats = metrics.compute_stats(r, res.holdings, res.trades, res.gross, b, trial_sharpes, p, res.funding)
    bstats = None
    if b is not None and not is_bench:
        bres = bench.result
        bstats = metrics.compute_stats(b, bres.holdings.reindex(r.index), bres.trades.reindex(r.index),
                                       bres.gross.reindex(r.index), b, None, p, bres.funding)
    ann = metrics.annual_returns(r)
    bann = metrics.annual_returns(b) if b is not None else None
    mon = metrics.monthly_returns(r)
    block = {
        "start": f"{r.index[0]:%Y-%m-%d}",
        "end": f"{r.index[-1]:%Y-%m-%d}",
        "start_note": res.start_note,
        "cost_bps": res.cost_bps,
        "calendar": res.calendar,
        "periods_per_year": p,
        "benchmark_id": bench.id if bench is not None else None,
        "stats": stats,
        "benchmark_stats": bstats,
        "equity": {"dates": _dates(r.index), "values": metrics.nav(r).tolist(),
                   "benchmark": metrics.nav(b).tolist() if b is not None else None},
        "drawdown": {"dates": _dates(r.index), "values": metrics.drawdown(r).tolist(),
                     "benchmark": metrics.drawdown(b).tolist() if b is not None else None},
        "annual_returns": [{"year": int(y), "return": v, "benchmark": (bann.get(y) if bann is not None else None)}
                           for y, v in ann.items()],
        "monthly_returns": [{"month": str(m), "return": v} for m, v in mon.items()],
    }
    return block, stats


def live_block(sid: str, registry: dict, market: MarketData, ledger_dir: Path,
               calendar: str = cal.NYSE) -> dict | None:
    """The ``live`` block from ledger/ (None if the strategy was never registered)."""
    reg = registry.get(sid)
    if reg is None:
        return None
    rows = ledger.read_rows(ledger_dir, sid)
    days = len(rows)
    out = {
        "start": reg["live_start"],
        "end": f"{rows.index[-1]:%Y-%m-%d}" if days else reg["live_start"],
        "version": int(reg["versions"][-1]["version"]),
        "versions": [{"version": int(v["version"]), "code_hash": v["code_hash"], "from": v["from"],
                      "settings": v.get("settings")} for v in reg["versions"]],
        "days": days,
        "stats": None,
        "total_return": float(rows["nav"].iloc[-1]) - 1.0 if days else None,
        "equity": {"dates": _dates(rows.index), "values": rows["nav"].astype(float).tolist()},
        "recent": [{"date": f"{d:%Y-%m-%d}", "version": int(x["version"]), "return": float(x["ret"]),
                    "nav": float(x["nav"])}
                   for d, x in rows.tail(30).iterrows()],
    }
    if days >= config.LIVE_MIN_DAYS_FOR_STATS:
        ret = rows["ret"].astype(float)
        cost = rows["cost"].astype(float)
        hold = pd.DataFrame([json.loads(w) for w in rows["weights"]], index=rows.index).fillna(0.0)
        spec = config.CALENDARS[calendar]
        bench_rows = ledger.read_rows(ledger_dir, spec["benchmark_id"])
        bench = bench_rows["ret"].astype(float) if len(bench_rows) else None
        own = {cal.CRYPTO: market.crypto, cal.FOREX: market.forex, cal.FUTURES: market.futures}.get(calendar) or market
        out["stats"] = metrics.compute_stats(ret, hold, None, ret + cost, bench, None, int(spec["periods_per_year"]),
                                             costs.funding(own, hold.sum(axis=1)))
    return out


def last_rebalance(res: bt.BacktestResult) -> str | None:
    """Date of the last executed rebalance in the reported period, or None if there was none.

    That is the later of (a) the last session with a non-zero trade and (b) the
    execution session (decision + EXEC_LAG) of the last decision whose order has
    executed by the last session. (b) also counts a rebalance that traded nothing
    because the holdings were already on target. Since then the holdings have only
    drifted with prices.
    """
    idx = res.holdings.index
    if not len(idx):
        return None
    dates = list(res.trades.index[res.trades.abs() > 1e-12])
    for d in res.decisions:
        if d in idx:  # decisions before OOS_START execute before reporting starts
            k = idx.get_loc(d) + config.EXEC_LAG
            if k < len(idx):
                dates.append(idx[k])
    return f"{max(dates):%Y-%m-%d}" if dates else None


def current_weights(res: bt.BacktestResult) -> dict:
    """End-of-day holdings on the last session (non-zero weights only), plus ``last_rebalance``."""
    last = res.holdings.iloc[-1]
    w = {t: float(x) for t, x in last.items() if abs(x) > 1e-9}
    return {"date": f"{res.holdings.index[-1]:%Y-%m-%d}", "weights": w, "cash": 1.0 - float(last.sum()),
            "last_rebalance": last_rebalance(res)}


def correlation_block(runs: list[StrategyRun], sessions: pd.DatetimeIndex | None = None) -> tuple[dict, dict[str, int]]:
    """correlation.json content and {id: cluster number} for active runs.

    With ``sessions`` (the NYSE sessions), every series is put on them first, so
    crypto strategies (every day) are compared on the same dates as the others.
    """
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import squareform

    act = [r for r in runs if r.status == "active" and r.ok]
    ids = [r.id for r in act]
    method = ("Pearson correlation of daily net returns since OOS start, on NYSE sessions (crypto "
              "returns compounded into them); average-linkage clustering on 1 - correlation, cut at 1 - threshold")
    out = {"method": method, "threshold": config.CLUSTER_THRESHOLD, "ids": ids,
           "names": [r.entry.name for r in act], "matrix": [], "clusters": []}
    if not act:
        return out, {}
    if sessions is None:
        df = pd.DataFrame({r.id: r.result.returns for r in act})
    else:
        df = pd.DataFrame({r.id: on_sessions(r.result, r.result.returns, sessions) for r in act})
    corr = df.corr()
    out["matrix"] = corr.where(corr.notna(), None).to_numpy().tolist()
    if len(ids) == 1:
        labels = [1]
    else:
        dist = np.array((1.0 - corr.fillna(0.0)).clip(lower=0.0), dtype=float)  # writable copy
        np.fill_diagonal(dist, 0.0)
        z = linkage(squareform(dist, checks=False), method="average")
        labels = fcluster(z, t=1.0 - config.CLUSTER_THRESHOLD, criterion="distance").tolist()
    renum: dict[int, int] = {}
    for lab in labels:  # number clusters 1, 2, ... in order of first appearance in ids
        renum.setdefault(lab, len(renum) + 1)
    cluster_of = {sid: renum[lab] for sid, lab in zip(ids, labels)}
    out["clusters"] = [{"cluster": c, "members": [s for s in ids if cluster_of[s] == c]}
                       for c in sorted(set(cluster_of.values()))]
    return out, cluster_of


# --------------------------------------------------------------------------- #
# writing everything
# --------------------------------------------------------------------------- #
def write_results(runs: list[StrategyRun], market: MarketData, out_dir: Path = config.RESULTS_DIR,
                  ledger_dir: Path = config.LEDGER_DIR, generated_at: str | None = None) -> list[dict]:
    """Write results/index.json, strategies/<id>.json, returns.json, correlation.json.

    Returns the index rows (also used for the console summary).
    """
    out_dir = Path(out_dir)
    registry = ledger.read_registry(ledger_dir)
    trials = [r for r in runs if r.status == "active" and r.ok and not r.entry.is_benchmark]
    trial_sharpes = [metrics.daily_sharpe(r.result.returns, r.result.periods_per_year) for r in trials]
    sessions = market.prices.index
    corr, cluster_of = correlation_block(runs, sessions)
    first = sessions[bt.first_oos_index(sessions)]

    rows = []
    (out_dir / "strategies").mkdir(parents=True, exist_ok=True)
    for run in runs:
        meta = run.entry.meta or {"id": run.id, "name": run.id}
        is_trial = run in trials
        bench = benchmark_for(run, runs)
        bt_block, stats = (backtest_block(run, market, bench, trial_sharpes if is_trial else None)
                           if run.ok else (None, None))
        live = live_block(run.id, registry, market, ledger_dir, run.calendar)
        bench_ret = bench.result.returns if (bench is not None and bench.ok and run.id != bench.id) else None
        decay = metrics.decay_block(meta, run.result.returns if run.ok else None, bench_ret,
                                    run.result.periods_per_year if run.ok else config.TRADING_DAYS)
        factor_ret = None
        if run.ok:   # the factors are on NYSE sessions: put crypto days on them first
            factor_ret = on_sessions(run.result, run.result.returns - run.result.funding, sessions).dropna()
        stub = run.status == "not_replicable"
        detail = {
            "id": run.id,
            "meta": meta,
            "code": None if stub else run.entry.code,
            "code_hash": None if stub else run.entry.code_hash,
            "status": run.status,
            "error": run.error,
            "validation": run.validation,
            "backtest": bt_block,
            "live": None if stub else live,
            "decay": decay,
            "factors": metrics.factor_regression(factor_ret, market.factors) if run.ok else None,
            "current_weights": current_weights(run.result) if run.ok else None,
        }
        write_json(out_dir / "strategies" / f"{run.id}.json", detail)

        paper = meta.get("paper")
        rows.append({
            "id": run.id,
            "name": meta.get("name", run.id),
            "status": run.status,
            "status_reason": (run.error[:500] if run.error else meta.get("status_reason")),
            "origin": meta.get("origin"),
            "verified": bool(meta.get("verified", False)),
            "is_benchmark": bool(meta.get("is_benchmark", False)),
            "category": meta.get("category"),
            "asset_class": meta.get("asset_class", []),
            "instruments": meta.get("instruments", []),
            "rebalance": meta.get("rebalance"),
            "calendar": run.calendar,
            "summary": meta.get("summary"),
            "paper": {k: paper.get(k) for k in INDEX_PAPER_KEYS} if paper else None,
            "backtest": ({k: stats[k] for k in INDEX_BACKTEST_KEYS}
                         | {"start": bt_block["start"], "start_note": bt_block["start_note"]}) if stats else None,
            "live": ({k: live.get(k) for k in ("start", "end", "days", "total_return")}
                     | {"sharpe": (live["stats"] or {}).get("sharpe")}) if (live and not stub) else None,
            "decay": {k: decay[k] for k in ("paper_sharpe", "paper_sharpe_checked", "oos_start", "oos_sharpe", "delta")},
            "deflated_sharpe": stats["deflated_sharpe"] if stats else None,
            "turnover": stats["turnover"] if stats else None,
            "breakeven_bps": stats["breakeven_bps"] if stats else None,
            "cluster": cluster_of.get(run.id),
        })

    # remove detail files of strategies that no longer exist
    keep = {f"{r.id}.json" for r in runs}
    for p in (out_dir / "strategies").glob("*.json"):
        if p.name not in keep:
            p.unlink()

    now = generated_at or pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    index = {
        "generated_at": now,
        "oos_start": config.OOS_START,
        "data_start": f"{first:%Y-%m-%d}",
        "data_end": f"{market.end:%Y-%m-%d}",
        "n_trials": len(trials),
        "benchmark_id": config.BENCHMARK_ID,
        "backtests": dict(library.LAST_REUSE) or None,
        "config": {
            "oos_start": config.OOS_START, "exec_lag": config.EXEC_LAG,
            "cost_bps": config.COST_BPS, "half_spread_bps": config.HALF_SPREAD_BPS,
            "borrow_spread_bps": config.BORROW_SPREAD_BPS, "short_borrow_bps": config.SHORT_BORROW_BPS,
            "hard_to_borrow_bps": config.HARD_TO_BORROW_BPS, "max_gross_leverage": config.MAX_GROSS_LEVERAGE,
            "oos_min_days": config.OOS_MIN_DAYS, "min_backtest_years": config.MIN_BACKTEST_YEARS,
            "factor_model": config.FACTOR_MODEL, "factor_se": f"Newey-West HAC, {config.NEWEY_WEST_LAGS} lags",
            "cluster_threshold": config.CLUSTER_THRESHOLD,
            "crypto": {"cost_bps": config.CRYPTO_COST_BPS, "borrow_spread_bps": config.CRYPTO_BORROW_SPREAD_BPS,
                       "days_per_year": config.CRYPTO_DAYS_PER_YEAR, "benchmark_id": config.CRYPTO_BENCHMARK_ID,
                       "intraday_tickers": list(config.CRYPTO_INTRADAY_TICKERS)},
            "forex": {"cost_bps": config.FOREX_COST_BPS, "financing_spread_bps": config.FOREX_FINANCING_SPREAD_BPS,
                      "days_per_year": config.FOREX_DAYS_PER_YEAR, "benchmark_id": config.FOREX_BENCHMARK_ID,
                      "currencies": list(config.FOREX_CURRENCIES),
                      "rate_series": {c: s for c, (s, _) in config.FOREX_RATE_SERIES.items()}},
            "futures": {"cost_bps": config.FUTURES_COST_BPS, "roll_cost": "the position is traded twice",
                        "days_per_year": config.TRADING_DAYS, "benchmark_id": config.FUTURES_BENCHMARK_ID,
                        "max_rank": config.FUTURES_MAX_RANK,
                        "roll": (f"most open interest (previous session's) among the nearest "
                                 f"{config.FUTURES_ROLL_CANDIDATES} months with real open interest, never back"),
                        "markets": {f"{r}=F": name for r, (name, _) in config.FUTURES_ROOTS.items()}},
            "universes": {name: {"name": u["name"], "data_start": config.UNIVERSE_DATA_START,
                                 "members_today": (int(market.universes[name].members.iloc[-1].sum())
                                                   if name in market.universes else None),
                                 "stocks": (int(market.universes[name].members.shape[1])
                                            if name in market.universes else None)}
                          for name, u in config.UNIVERSES.items()},
        },
        "strategies": rows,
    }
    write_json(out_dir / "index.json", index, indent=1)

    act = [r for r in runs if r.status == "active" and r.ok]
    dates = sessions[sessions >= first]
    write_json(out_dir / "returns.json", {
        "dates": _dates(dates),
        "series": {r.id: on_sessions(r.result, r.result.returns, dates).tolist() for r in act},
    })
    write_json(out_dir / "correlation.json", corr, indent=1)
    return rows


def print_summary(runs: list[StrategyRun], rows: list[dict] | None = None) -> None:
    """Readable console table of every strategy."""
    by_id = {r["id"]: r for r in rows or []}

    def pct(x):
        return f"{x * 100:7.2f}%" if x is not None else "       -"

    def num(x, w=6):
        return f"{x:{w}.2f}" if x is not None else " " * (w - 1) + "-"

    print(f"\n{'id':38} {'status':15} {'CAGR':>8} {'vol':>8} {'Sharpe':>6} {'maxDD':>8} {'turn':>6} {'DSR':>6}")
    print("-" * 102)
    for run in runs:
        row = by_id.get(run.id) or {}
        st, turn, dsr = row.get("backtest"), row.get("turnover"), row.get("deflated_sharpe")
        if run.ok and st is None:  # --only dry run: no index rows, compute here (no DSR)
            st = metrics.compute_stats(run.result.returns, trades=run.result.trades,
                                       periods=run.result.periods_per_year)
            turn = st["turnover"]
        if st:
            print(f"{run.id:38} {run.status:15} {pct(st['cagr'])} {pct(st['vol'])} {num(st['sharpe'])} "
                  f"{pct(st['max_drawdown'])} {num(turn)} {num(dsr)}")
        else:
            print(f"{run.id:38} {run.status:15}")
        if run.error:
            print(f"    ! {run.error.splitlines()[0][:300]}")
