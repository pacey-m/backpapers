"""Does our copy of a strategy earn what its paper says, over the paper's own years?

    python -m engine.reproduce --vault ../backpapers-data      # checks what is new, writes the vault's checks/

A copy that cannot roughly match the authors' result on the authors' own years is not their
strategy, whatever it earned since. So every active strategy whose paper states a result
(meta.paper.noted or .reported) and its sample years is run over those years by the same engine and
compared with it.

THE ONE EXCEPTION TO RULE 1 (the owner's decision, 2026-12-31): this looks at returns from before
2018. They are used for this check only. The answers go to the private vault (checks/reproduction.csv),
never into this repo, results/ or the website, and nothing else in the engine reads them.

How it is judged (:func:`judge`): the Sharpe ratio before trading costs (is it the same strategy? what
it costs us is the backtest's question), against half the paper's. A short sample proves little either
way, so within one standard error (1 / sqrt(years)) the answer is "unclear".

Older prices come from Yahoo, the ECB and FRED, downloaded into a temporary folder. Futures start in
2012 (the vault). S&P 500 universes keep their usual start, because the prices of stocks that left the
index begin in 2016. Intraday strategies are not checked.
"""
from __future__ import annotations

import argparse
import logging
import math
import multiprocessing as mp
import os
import sys
import tempfile
from contextlib import contextmanager
from datetime import date
from pathlib import Path

import pandas as pd

from engine import backtest as bt
from engine import calendar as cal
from engine import config, data, library, loader, metrics, store
from engine import universe as uni

log = logging.getLogger(__name__)

#: Raise it when the way of judging changes: every strategy is then checked again.
VERSION = 2
OLD_DATA_START = "1990-01-01"
OLD_START = "1993-01-01"        # three years of warm-up, as the normal backtest has
MIN_YEARS = 3.0
#: At least this share of the paper's years must have prices, or we would be testing another period;
#: ENOUGH_YEARS of them always do (a paper on 1926-2012 would otherwise need 29 years of prices).
MIN_SHARE = 1 / 3
ENOUGH_YEARS = 10.0
TIMEOUT_S = 300
MARKET = {cal.NYSE: "SPY", cal.FUTURES: "SPY", cal.FOREX: "SPY", cal.CRYPTO: "BTC-USD"}
COLUMNS = ["id", "verdict", "why", "confidence", "start", "end", "years", "paper_sharpe", "our_sharpe",
           "our_sharpe_without_market", "checked", "key"]


# --------------------------------------------------------------------------- #
# what the paper says, and the judgement
# --------------------------------------------------------------------------- #
def claim(meta: dict) -> dict | None:
    """The paper's result {sharpe, annual_return, annual_vol} (checked figures before noted ones), or
    None if it states neither a Sharpe ratio nor a return, or not its sample years."""
    paper = meta.get("paper") or {}
    if not (paper.get("sample_start") and paper.get("sample_end")):
        return None
    for block in (paper.get("reported"), paper.get("noted")):
        if block and (block.get("sharpe") is not None or block.get("annual_return") is not None):
            return {k: block.get(k) for k in ("sharpe", "annual_return", "annual_vol")}
    return None


def wanted_sharpe(said: dict, our_vol: float) -> float | None:
    """The paper's Sharpe ratio; without one its return over its volatility, or over ours."""
    if said["sharpe"] is not None:
        return float(said["sharpe"])
    vol = said["annual_vol"] or our_vol
    return float(said["annual_return"]) / vol if vol else None


def judge(paper: float, ours: float, years: float) -> str:
    """"reproduced": at least half the paper's Sharpe, and one standard error above zero;
    "not reproduced": more than one standard error below half of it; else "unclear"."""
    error = 1 / math.sqrt(years)
    if ours >= paper / 2 and ours >= error:
        return "reproduced"
    return "not reproduced" if ours + error < paper / 2 else "unclear"


# --------------------------------------------------------------------------- #
# older prices
# --------------------------------------------------------------------------- #
@contextmanager
def older_prices(vault: Path):
    """The engine on prices from 1990: its settings point to a temporary folder that has the vault's
    futures and spreads and nothing else, so everything else is downloaded there from the start."""
    names = ("DATA_START", "OOS_START", "VAULT_DIR", "CACHE_DIR")
    before = {n: getattr(config, n) for n in names}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "vault" / "data"
        root.mkdir(parents=True)
        for name in ("status.json", "spreads.csv", "futures"):
            if (vault / "data" / name).exists():
                (root / name).symlink_to((vault / "data" / name).resolve())
        config.DATA_START, config.OOS_START = OLD_DATA_START, OLD_START
        config.VAULT_DIR, config.CACHE_DIR = root.parent, Path(tmp) / "cache"
        try:
            yield
        finally:
            for n, value in before.items():
                setattr(config, n, value)


# --------------------------------------------------------------------------- #
# one strategy
# --------------------------------------------------------------------------- #
def without_market(returns: pd.Series, market: pd.Series) -> pd.Series:
    """``returns`` less their beta times the market's."""
    both = pd.concat([returns, market], axis=1, join="inner").dropna()
    r, m = both.iloc[:, 0], both.iloc[:, 1]
    return r - (r.cov(m) / m.var() if m.var() > 0 else 0.0) * m


def check(entry: loader.StrategyEntry, market: data.MarketData) -> dict:
    """The row of one strategy (COLUMNS). Never raises: what cannot be run is "not testable"."""
    meta, said = entry.meta, claim(entry.meta)
    row = dict.fromkeys(COLUMNS) | {"id": entry.id, "confidence": (meta.get("replication") or {}).get("confidence"),
                                    "checked": f"{date.today()}", "key": key_of(entry)}
    first, last = int(meta["paper"]["sample_start"]), int(meta["paper"]["sample_end"])
    start = max(f"{first}-01-01", config.OOS_START)

    def too_short(years: float) -> dict | None:
        if years >= max(MIN_YEARS, min(ENOUGH_YEARS, MIN_SHARE * (last - first + 1))):
            return None
        return row | {"verdict": "not testable", "years": round(years, 1),
                      "why": f"prices cover only {years:.1f} of the paper's years {first}-{last}"}

    if short := too_short(max(last + 1 - int(start[:4]), 0.0)):     # known without a backtest
        return short
    try:
        with library._time_limit(TIMEOUT_S):
            result = bt.check_traded(bt.run_backtest(loader.load_strategy_class(entry)(), market, oos_start=start))
    except Exception as exc:
        return row | {"verdict": "not testable", "why": f"{type(exc).__name__}: {exc}"[:300]}
    ours = result.gross.loc[:f"{last}-12-31"]
    periods = result.periods_per_year
    years = len(ours) / periods
    if short := too_short(years):
        return short
    paper = wanted_sharpe(said, float(ours.std()) * math.sqrt(periods))
    sharpe = metrics.sharpe(ours, periods)
    if paper is None or paper <= 0 or sharpe is None:
        return row | {"verdict": "not testable", "why": "the paper reports no gain to compare with"}
    where = market if result.calendar != cal.CRYPTO else market.crypto
    ticker = MARKET[result.calendar]
    rest = without_market(ours, where.prices[ticker].pct_change()) if ticker in where.prices else None
    return row | {"verdict": judge(paper, sharpe, years), "start": f"{ours.index[0]:%Y-%m-%d}",
                  "end": f"{ours.index[-1]:%Y-%m-%d}", "years": round(years, 1), "paper_sharpe": round(paper, 3),
                  "our_sharpe": round(sharpe, 3),
                  "our_sharpe_without_market": None if rest is None or (s := metrics.sharpe(rest, periods)) is None
                  else round(s, 3)}


def key_of(entry: loader.StrategyEntry) -> str:
    """Changes when a strategy has to be checked again: its code, the paper's figures or years, or the judging."""
    paper, said = entry.meta["paper"], claim(entry.meta) or {}
    return "|".join(str(x) for x in (VERSION, entry.code_hash, paper.get("sample_start"), paper.get("sample_end"),
                                     *said.values(), (entry.meta.get("replication") or {}).get("confidence")))


# --------------------------------------------------------------------------- #
# all of them
# --------------------------------------------------------------------------- #
_WORK: dict = {}


def _one(i: int) -> dict:
    return check(_WORK["entries"][i], _WORK["market"])


def check_all(entries: list[loader.StrategyEntry], load=data.load_market, workers: int | None = None) -> list[dict]:
    """Rows of ``entries``, side by side in forked processes that share the market."""
    if not entries:
        return []
    tickers = library.required_tickers(entries)
    _WORK.update(entries=entries, market=load(sorted({*tickers, *MARKET.values()}), with_factors=False))
    try:
        with mp.get_context("fork").Pool(workers or os.cpu_count()) as pool:
            return pool.map(_one, range(len(entries)), chunksize=1)
    finally:
        _WORK.clear()


def to_check(entries: list[loader.StrategyEntry]) -> list[loader.StrategyEntry]:
    """The active daily strategies whose paper states a result and its years."""
    return [e for e in entries if e.meta and e.code is not None and e.status == "active" and not e.is_benchmark
            and e.meta.get("rebalance") != "I" and claim(e.meta)]


def run(vault: Path, entries: list[loader.StrategyEntry] | None = None) -> pd.DataFrame:
    """Check what is new or changed, and write the vault's checks/reproduction.csv."""
    vault = Path(vault).resolve()
    if vault == config.ROOT or config.ROOT in vault.parents:
        raise ValueError("the answers are private: they go to the data vault, never into this repo")
    path = vault / "checks" / "reproduction.csv"
    old = pd.read_csv(path).set_index("id") if path.exists() else pd.DataFrame(columns=COLUMNS).set_index("id")
    wanted = to_check(loader.discover() if entries is None else entries)
    new = [e for e in wanted if e.id not in old.index or old.loc[e.id, "key"] != key_of(e)]
    index = [e for e in new if any(uni.is_universe(t) for t in e.meta["instruments"])]
    rows = check_all(index)
    with older_prices(vault):
        rows += check_all([e for e in new if e not in index])
    kept = old.loc[[e.id for e in wanted if e not in new]].reset_index()
    out = pd.concat([d for d in (kept, pd.DataFrame(rows, columns=COLUMNS)) if len(d)] or [pd.DataFrame(columns=COLUMNS)])
    out = out[COLUMNS].sort_values("id")
    store.write_text(path, out.to_csv(index=False, lineterminator="\n"))
    print(f"{len(new)} checked, {len(kept)} unchanged")
    print(pd.crosstab(out["confidence"], out["verdict"]).to_string() if len(out) else "nothing to check")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--vault", type=Path, default=config.VAULT_DIR, help="folder of the private data vault")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(message)s", stream=sys.stdout)
    config.VAULT_DIR = args.vault.resolve()
    config.FUTURES_DATA_DIR = config.VAULT_DIR / "data" / "futures"
    run(args.vault)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
