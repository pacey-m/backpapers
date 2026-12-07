"""Weekly walk-forward selection of BTC/ETH trend configurations.

Paper: Seregi, T. (2026), "Alpha Sentient: Walk-Forward Cryptocurrency
Backtesting and Negative Strategy Results (2024-2026)", SSRN Working Paper.
doi:10.2139/ssrn.7747878

Rules (meta.json "rules"):
1. Universe: BTC-USD and ETH-USD daily closes on the crypto calendar (every UTC
   day is a session). The strategy is evaluated every session (rebalance D), but
   the set of selected configurations changes only once a week.
2. Define 24 configurations as the product of 2 assets (BTC-USD, ETH-USD),
   4 lookbacks N in {10, 20, 50, 100} days and 3 rule types.
3. Rule type A, momentum long/flat: position +1 if close_t / close_{t-N} - 1 > 0,
   else 0.
4. Rule type B, moving-average long/flat: position +1 if close_t is above the
   simple average of the last N closes (including t), else 0.
5. Rule type C, momentum long/short: position +1 if close_t / close_{t-N} - 1 > 0,
   else -1.
6. Simulate each configuration's daily net return. On day t its return is
   pos_{t-1} * (close_t / close_{t-1} - 1) - 0.0025 * |pos_{t-1} - pos_{t-2}|,
   where pos_{t-1} is the signal computed at the close of day t-1.
7. Selection runs on the last session of each week (Sunday on the crypto
   calendar), using data up to and including that day. Compute each
   configuration's trailing 30-day performance as the compounded product of
   (1 + daily net return) over the last 30 days, minus 1.
8. Rank the 24 configurations by trailing 30-day performance, highest first.
   Select the top 3 among those with strictly positive performance (possibly
   fewer, or none). Break ties by lower list index, in the order asset (BTC
   first), rule type (A, B, C), then lookback (ascending).
9. Keep the selected set fixed until the next weekly selection. The first
   selection happens on the first weekly decision date at which all 24
   configurations have 30 days of simulated returns. Before that, hold nothing.
10. Every session, set each asset's target weight to the sum, over the selected
    configurations trading that asset, of (1/3) * that configuration's current
    position, computed from today's close.
11. Each configuration controls a fixed one-third slice of NAV. Gross exposure is
    at most 1; unused slices stay in cash. Return 'no change' when the target
    weights equal the current weights.

Implementation notes
* Stateless: every call re-simulates all 24 configurations over the price
  window. Signals and simulated returns only look backwards, so slicing the
  result at the most recent Sunday <= t gives exactly the selection made with
  data up to that Sunday.
* The simulation charges pos_{t-2} = 0 on the first simulated day of the window
  (only affects rows far before the 30-day ranking window).
* If any configuration lacks 30 valid simulated returns at the selection Sunday,
  or no Sunday is in the window, nothing is selected (hold nothing).
* "Current weights" are read as the target computed for the previous session:
  held weights drift with prices between trades, so comparing against them would
  force a trade almost every day. 'No change' (None) is returned when today's
  target equals yesterday's target and the held direction of each asset (long,
  short or flat) already matches it; otherwise the full target is sent.
* lookback = 150 days: 132 rows cover the 30 returns, their two lagged positions
  and the 100-day signal, plus up to 6 days since the Sunday and one extra day
  for yesterday's target.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["BTC-USD", "ETH-USD"]
RULES = ["A", "B", "C"]
LOOKBACKS = [10, 20, 50, 100]
COST = 0.0025
PERF_DAYS = 30
TOP_K = 3
SLICE = 1.0 / 3.0
SUNDAY = 6

CONFIGS = [(a, r, n) for a in ASSETS for r in RULES for n in LOOKBACKS]


def _positions(prices: pd.DataFrame) -> pd.DataFrame:
    """Daily position of every configuration (NaN where not computable)."""
    cols = {}
    for i, (asset, rule, n) in enumerate(CONFIGS):
        close = prices[asset]
        if rule == "B":
            ref = close.rolling(n, min_periods=n).mean()
        else:
            ref = close.shift(n)
        up = (close > ref).astype(float)
        if rule == "C":
            pos = up * 2.0 - 1.0
        else:
            pos = up
        cols[i] = pos.where(ref.notna() & close.notna())
    return pd.DataFrame(cols, index=prices.index)


def _net_returns(prices: pd.DataFrame, pos: pd.DataFrame) -> pd.DataFrame:
    cols = {}
    for i, (asset, _, _) in enumerate(CONFIGS):
        r = prices[asset].pct_change()
        lag1 = pos[i].shift(1)
        lag2 = pos[i].shift(2).fillna(0.0)
        cols[i] = lag1 * r - COST * (lag1 - lag2).abs()
    return pd.DataFrame(cols, index=prices.index)


def _select(net: pd.DataFrame, sunday_idx: np.ndarray, k: int) -> list[int]:
    """Configurations selected at the most recent Sunday at or before row k."""
    eligible = sunday_idx[sunday_idx <= k]
    if len(eligible) == 0:
        return []
    d = int(eligible[-1])
    if d + 1 < PERF_DAYS:
        return []
    window = net.iloc[d + 1 - PERF_DAYS: d + 1]
    if window.isna().to_numpy().any():
        return []
    perf = (1.0 + window).prod() - 1.0
    ranked = sorted(range(len(CONFIGS)), key=lambda i: (-float(perf[i]), i))
    return [i for i in ranked if float(perf[i]) > 0.0][:TOP_K]


def _target(pos: pd.DataFrame, selected: list[int], k: int) -> dict[str, float]:
    w = {a: 0.0 for a in ASSETS}
    for i in selected:
        p = pos[i].iloc[k]
        if pd.notna(p):
            w[CONFIGS[i][0]] += SLICE * float(p)
    return w


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        pos = _positions(prices)
        net = _net_returns(prices, pos)
        sunday_idx = np.flatnonzero(prices.index.day_of_week == SUNDAY)

        today = len(prices) - 1
        target = _target(pos, _select(net, sunday_idx, today), today)

        if today >= 1:
            prev = _target(pos, _select(net, sunday_idx, today - 1), today - 1)
            same_target = all(abs(target[a] - prev[a]) < 1e-12 for a in ASSETS)
            same_side = all(
                np.sign(float(ctx.holdings.get(a, 0.0))) == np.sign(target[a])
                for a in ASSETS
            )
            if same_target and same_side:
                return None

        return {a: float(target[a]) for a in ASSETS}
