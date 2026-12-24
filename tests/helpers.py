"""Synthetic data builders shared by the tests (no network)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config
from engine.data import MarketData, make_market


def synth_prices(tickers=("A", "B"), start="2016-06-01", end="2018-12-31", seed=0,
                 daily_returns: dict[str, float] | None = None, calendar: str = cal.NYSE) -> pd.DataFrame:
    """Prices on real sessions of ``calendar``. Random walk, or constant daily returns if given."""
    idx = cal.sessions(start, end, calendar)
    if daily_returns is not None:
        r = np.column_stack([np.full(len(idx), daily_returns[t]) for t in tickers])
    else:
        rng = np.random.default_rng(seed)
        r = rng.normal(0.0004, 0.01, (len(idx), len(tickers)))
    r[0] = 0.0
    return pd.DataFrame(100.0 * np.cumprod(1.0 + r, axis=0), index=idx, columns=list(tickers))


def synth_minutes(tickers=("A", "B"), start="2016-06-01", end="2018-12-31", seed=0, vol=0.0006, gap=0.004,
                  calendar: str = cal.NYSE):
    """Synthetic adjusted 1-minute bars on the real minute grid (NYSE: early closes included;
    crypto: every UTC day, 1,440 minutes, no overnight gap).

    Returns (IntradayData, daily closes = each session's last minute close).
    """
    from engine import alpaca, coinbase, dukascopy
    from engine.intraday import IntradayData

    crypto = calendar == cal.CRYPTO
    continuous = calendar in (cal.CRYPTO, cal.FOREX)
    sessions = (coinbase.session_times(start, end) if crypto else
                dukascopy.session_times(start, end) if calendar == cal.FOREX else alpaca.session_times(start, end))
    idx, sid, starts, _ = IntradayData(sessions, {}, {}).grid()
    rng = np.random.default_rng(seed + 100)
    frames, closes = {}, {}
    for t in tickers:
        r = rng.normal(0.000003, vol, len(idx))
        jump = np.zeros(len(idx))
        if not continuous:
            jump[starts[:-1]] = rng.normal(0.0, gap, len(sessions))      # overnight gap into the open
        logp = np.log(100.0) + np.cumsum(r + jump)
        close = np.exp(logp)
        open_ = np.exp(logp - r)                                         # open = previous close * gap
        hi = np.maximum(open_, close) * (1 + np.abs(rng.normal(0, vol / 2, len(idx))))
        lo = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, vol / 2, len(idx))))
        vol_ = rng.integers(100, 5000, len(idx)).astype(float)
        frames[t] = pd.DataFrame({"open": open_, "high": hi, "low": lo, "close": close, "volume": vol_}, index=idx)
        closes[t] = pd.Series(close[starts[1:] - 1], index=sessions.index)
    return IntradayData.from_minutes(frames, sessions, continuous=continuous), pd.DataFrame(closes)


def synth_universe(name: str, sessions: pd.DatetimeIndex, n: int = 30, seed: int = 0):
    """A synthetic index universe (engine.universe.UniverseData) on ``sessions``.

    Stocks S00..S{n-1}, random walks. Members: S00..S19 from the start; on
    2018-03-01 S05 leaves and S20 joins; S07 is delisted on 2018-04-30 (its prices
    stop, and it leaves the index the next session); S21 lists on 2017-09-01 and
    joins on 2018-06-01. Prices from 2016-01-04 (like Alpaca's).
    """
    from engine.universe import UniverseData

    rng = np.random.default_rng(seed + 7)
    tickers = [f"S{k:02d}" for k in range(n)]
    r = rng.normal(0.0004, 0.015, (len(sessions), n))
    px = pd.DataFrame(100.0 * np.cumprod(1.0 + r, axis=0), index=sessions, columns=tickers)
    px.loc[px.index < pd.Timestamp("2016-01-04")] = np.nan
    px.loc[px.index > pd.Timestamp("2018-04-30"), "S07"] = np.nan
    px.loc[px.index < pd.Timestamp("2017-09-01"), "S21"] = np.nan
    members = pd.DataFrame(False, index=sessions, columns=tickers)
    members[tickers[:20]] = True
    members.loc[members.index >= pd.Timestamp("2018-03-01"), "S05"] = False
    members.loc[members.index >= pd.Timestamp("2018-03-01"), "S20"] = True
    members.loc[members.index > pd.Timestamp("2018-04-30"), "S07"] = False
    members.loc[members.index >= pd.Timestamp("2018-06-01"), "S21"] = True
    keep = [t for t in tickers if members[t].any()]
    return UniverseData(name, px[keep], members[keep], [], members[keep].sum(axis=1), ["synthetic"])


def synth_market(tickers=("A", "B"), start="2016-06-01", end="2018-12-31", seed=0, rf=0.0,
                 daily_returns=None, factors=False, intraday=False) -> MarketData:
    """MarketData with synthetic prices; optional synthetic Fama-French factors.

    Crypto pairs ("BTC-USD") get a market on the crypto calendar (every day),
    currency pairs ("EUR_USD") one on the forex calendar (weekdays, zero carry).
    An index name ("SP500") adds a synthetic index universe (synth_universe).
    ``intraday=True`` adds synthetic minute data (synth_minutes); the daily closes
    are then each session's last minute close.
    """
    from engine import universe as uni

    names, plain = uni.split_universe(tickers)
    calendar = cal.calendar_of(plain)
    if intraday:
        data, px = synth_minutes(plain, start, end, seed, calendar=calendar)
        return make_market(px, rf, None, data, calendar)
    px = synth_prices(plain, start, end, seed, daily_returns, calendar)
    ff = None
    if factors:
        rng = np.random.default_rng(seed + 1)
        cols = ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "MOM"]
        ff = pd.DataFrame(rng.normal(0, 0.01, (len(px), 6)), index=px.index, columns=cols)
        ff["RF"] = rf
    universes = {n: synth_universe(n, px.index, seed=seed) for n in names}
    return make_market(px, rf, ff, calendar=calendar, universes=universes)


def write_rates(root: Path, usd: float = 0.0) -> None:
    """The ECB and FRED files under the data folder ``root``: every currency at 1 euro and ``usd`` percent."""
    from engine import forex, store

    days = pd.date_range("2014-12-01", "2026-12-31")
    for name, columns, value in ((forex.ECB_FILE, config.FOREX_CURRENCIES, 1.0), (forex.RATES_FILE, config.FOREX_RATE_SERIES, usd)):
        store.write_csv(Path(root) / name, pd.DataFrame(value, index=days, columns=list(columns)))


def valid_meta(sid: str, instruments: list[str], rebalance: str = "M", status: str = "active",
               is_benchmark: bool = False) -> dict:
    """A meta.json dict that passes schemas/meta.schema.json."""
    return {
        "id": sid, "name": f"Test {sid}", "status": status,
        "status_reason": None if status == "active" else "Test reason.",
        "origin": "hand-coded", "verified": False, "is_benchmark": is_benchmark,
        "category": "benchmark" if is_benchmark else "other", "asset_class": ["equity"],
        "instruments": instruments, "rebalance": rebalance, "summary": "Test strategy.",
        "rationale": "Test.", "rules": ["Test rule."],
        "paper": None if is_benchmark else {
            "title": "A Test Paper", "authors": ["Someone"], "year": 2010, "url": "https://example.org",
            "sample_end": 2008, "reported": {"sharpe": 0.8}, "citation_verified": False},
        "replication": {"confidence": "high", "deviations": [], "data_needed": [], "free_data": True},
        "cost_bps": None, "added": "2026-11-20",
    }


def write_strategy(root: Path, sid: str, code: str | None, meta: dict) -> Path:
    """Create strategies-style folder root/sid with meta.json and (optionally) strategy.py."""
    d = Path(root) / sid
    d.mkdir(parents=True, exist_ok=True)
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    if code is not None:
        (d / "strategy.py").write_text(code, encoding="utf-8")
    return d


HEADER = (
    "from __future__ import annotations\n"
    "import math\n"
    "import numpy as np\n"
    "import pandas as pd\n"
    "from engine.interface import BaseStrategy, Context\n\n"
)


def strategy_code(universe: list[str], body: str, rebalance: str = "M", lookback: int = 5,
                  extra: str = "") -> str:
    """Source of a strategy.py whose weights() is ``body`` (indented 8 spaces)."""
    return (HEADER + extra +
            f"class Strategy(BaseStrategy):\n"
            f"    universe = {universe!r}\n"
            f"    rebalance = {rebalance!r}\n"
            f"    lookback = {lookback}\n\n"
            f"    def weights(self, prices, ctx):\n"
            + "".join(f"        {line}\n" for line in body.strip().splitlines()))
