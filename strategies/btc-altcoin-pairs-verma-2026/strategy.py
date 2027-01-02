"""Bitcoin versus large altcoins pairs trading.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean
Reversion Fails to Pay What Investors Capture after Execution and Costs".
arXiv:2612.49486

Rules (meta.json "rules"):
1. Trade nine pairs, each of Bitcoin (the first asset) and one other coin (the
   second asset): ETH, XRP, BCH, ADA, LTC, XEM, XLM, NEO and DASH, all against
   USD. The paper takes the nine other coins that were largest in January 2018;
   the exact names are our choice. Sessions are calendar days with UTC closes.
2. Hedge: for each pair and each calendar year, h is the OLS slope (with
   intercept) of the coin's daily simple returns on Bitcoin's daily simple
   returns over the two preceding calendar years (simple returns and intercept
   are our choice). It is re-estimated each January. A pair is not traded in a
   year if either coin lacks these two years of prices or if h is not positive
   (our choice).
3. Gap and score: g_t = (h * ln P_BTC,t - ln P_coin,t) / (1 + h). The score is
   z_t = (g_t - mean) / standard deviation, where both statistics are taken over
   the 60 daily gaps before day t (day t excluded), all computed with the same
   h. The sample standard deviation is our choice.
4. Entry: when a pair has no position and z_t > 2 at the close, buy the coin with
   weight 1/(1+h) and short Bitcoin with weight h/(1+h). When z_t < -2, buy
   Bitcoin with weight h/(1+h) and short the coin with weight 1/(1+h). These
   weights are fractions of the pair's capital, and the trade is executed at the
   next close. Each pair holds at most one position at a time.
5. Exit: a position opened after z > 2 gets its exit signal on the first later
   close with z <= 0, and one opened after z < -2 on the first later close with
   z >= 0. It is closed at the following close. The 60-day mean and standard
   deviation keep rolling forward every day.
6. An open position keeps the h of its signal day for both its weights and its
   gap until it is closed, even into a new year. There is no stop-loss, time
   limit, year-end close, stress filter or volatility scaling.
7. Portfolio: each of the nine pairs gets a fixed one-ninth of NAV (the equal
   split the paper uses for its portfolio of equity pairs, applied here to the
   coin pairs). The Bitcoin weights of all open pairs are netted. The share of a
   pair with no position stays in cash.
8. The first trading day is 1 January 2020, the first year whose two preceding
   calendar years (2018 and 2019) have full price histories for all the coins
   (requiring full years is our choice).

Implementation notes
* The state of each pair (flat or open, its side and the h of its signal day) is
  rebuilt on every call by replaying the daily signals from 1 January 2020 (the
  first signal day), so ``expanding = True``. A pair already beyond +/-2 on that
  day enters.
* The regression, the returns and the 60-day window use only days on which both
  Bitcoin and the coin have a price. "Two years of prices" means the pair's
  prices start by 1 January of the first year and reach 31 December of the
  second; isolated missing days inside are allowed.
* A pair with no price on a day is closed, and can enter again once prices
  return (with 60 earlier observations).
* On the day a pair gets its exit signal it does not open a new position, even
  if z has crossed to the opposite threshold: it still holds one at that close.
* When any pair enters or exits, the full target is returned (all open pairs at
  one-ninth each, Bitcoin netted); otherwise None, so positions drift.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BTC = "BTC-USD"
COINS = [
    "ETH-USD", "XRP-USD", "BCH-USD", "ADA-USD", "LTC-USD",
    "XEM-USD", "XLM-USD", "NEO-USD", "DASH-USD",
]
FIRST_DAY = pd.Timestamp("2020-01-01")
HEDGE_YEARS = 2
GAP_WINDOW = 60
ENTRY_Z = 2.0
PAIR_CAPITAL = 1.0 / len(COINS)


def hedge_ratio(joint: pd.DataFrame, coin: str, year: int) -> float | None:
    """OLS slope of the coin's returns on Bitcoin's over the two years before ``year``."""
    first = pd.Timestamp(year=year - HEDGE_YEARS, month=1, day=1)
    last = pd.Timestamp(year=year - 1, month=12, day=31)
    if joint.empty or joint.index[0] > first or joint.index[-1] < last:
        return None
    returns = joint.pct_change().loc[first:last].dropna()
    x = returns[BTC].to_numpy()
    y = returns[coin].to_numpy()
    dx = x - x.mean()
    variance = float((dx * dx).sum())
    if variance <= 0.0:
        return None
    h = float((dx * (y - y.mean())).sum()) / variance
    return h if h > 0.0 else None


def scores(joint: pd.DataFrame, coin: str, h: float, days: pd.Index) -> np.ndarray:
    """z of the hedged log-price gap on each of ``days`` (NaN where unknown)."""
    gap = (h * np.log(joint[BTC]) - np.log(joint[coin])) / (1.0 + h)
    past = gap.shift(1).rolling(GAP_WINDOW)
    std = past.std()
    z = (gap - past.mean()) / std.where(std > 0.0)
    return z.reindex(days).to_numpy()


def replay(prices: pd.DataFrame, coin: str) -> tuple[int, float, bool]:
    """State of one pair at the last row: (side, h, whether it changed that day).

    side +1 = long the coin, short Bitcoin; -1 = the reverse; 0 = flat.
    """
    pair = prices[[BTC, coin]].where(prices[[BTC, coin]] > 0.0)
    priced = pair.notna().all(axis=1).to_numpy()
    joint = pair.dropna()
    years = prices.index.year.to_numpy()
    start = int(prices.index.searchsorted(FIRST_DAY))

    hedges: dict[int, float] = {}
    z_by_year: dict[int, np.ndarray] = {}
    for year in range(FIRST_DAY.year, int(years[-1]) + 1):
        h = hedge_ratio(joint, coin, year)
        if h is not None:
            hedges[year] = h
            z_by_year[year] = scores(joint, coin, h, prices.index)

    side = 0
    signal_year = 0
    changed = False
    for i in range(start, len(prices)):
        changed = False
        if side != 0:
            # An open position is scored with the h of its signal day.
            if not priced[i] or side * z_by_year[signal_year][i] <= 0.0:
                side = 0
                changed = True
            continue
        year = int(years[i])
        if year not in z_by_year:
            continue
        z = z_by_year[year][i]
        if z > ENTRY_Z:
            side, signal_year, changed = 1, year, True
        elif z < -ENTRY_Z:
            side, signal_year, changed = -1, year, True

    return side, hedges.get(signal_year, 0.0), changed


class Strategy(BaseStrategy):
    universe = [BTC, *COINS]
    rebalance = "D"
    # 2017-11-09 (first day with every coin) to 2019-12-31: the first hedge window is complete.
    lookback = 783
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if prices.index[-1] < FIRST_DAY:
            return None

        target = {ticker: 0.0 for ticker in self.universe}
        any_change = False
        for coin in COINS:
            side, h, changed = replay(prices, coin)
            any_change = any_change or changed
            if side != 0:
                target[coin] += side * PAIR_CAPITAL / (1.0 + h)
                target[BTC] -= side * PAIR_CAPITAL * h / (1.0 + h)

        # With nothing held yet (the first decision), open whatever the replay says is on.
        if any_change or (not ctx.holdings and any(w != 0.0 for w in target.values())):
            return target
        return None
