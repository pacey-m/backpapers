"""Realized minus implied volatility spread (ETF long-short).

Paper: Bali, T. G. and Hovakimian, A. (2009), "Volatility Spreads and Expected
Stock Returns", Management Science 55(11), 1797-1812. doi:10.1287/mnsc.1090.1063

Rules (meta.json "rules"):
1. Traded ETFs and their implied volatility indices: SPY with ^VIX, QQQ with
   ^VXN, DIA with ^VXD, GLD with ^GVZ, USO with ^OVX. The indices always have
   zero weight.
2. At each month-end, compute each ETF's realized volatility: the sample
   standard deviation of its last 21 daily simple returns of adjusted closes,
   multiplied by the square root of 252.
3. Take each ETF's implied volatility as the latest close of its volatility
   index on or before the decision date, divided by 100. If there is no close
   within the last 5 sessions (the decision date and the 4 before it), leave the
   ETF out for this month. Also leave out an ETF without 21 returns.
4. Spread = realized volatility minus implied volatility.
5. Let N be the number of eligible ETFs. If N is at least 4, go long the 2 ETFs
   with the lowest spread, at +25% of NAV each, and short the 2 ETFs with the
   highest spread, at -25% of NAV each.
6. All other ETFs get zero weight. If N is below 4, hold no positions. Positions
   are held until the next month-end.

Implementation notes
* Returns are computed on each ETF's own non-missing closes.
* "Sessions" for the volatility index are rows of the price window.
* Ties in the spread are broken by the order of the ETF list in both legs. The
  short leg is picked from the ETFs not already in the long leg, so no ETF is in
  both.
* The engine's forced initial decision is not a month-end; the same calculation
  is applied there using the data up to that date.
* lookback = 30 sessions covers the 22 closes needed for 21 returns.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    ("SPY", "^VIX"),
    ("QQQ", "^VXN"),
    ("DIA", "^VXD"),
    ("GLD", "^GVZ"),
    ("USO", "^OVX"),
]
RV_WINDOW = 21
ANNUALISATION = 252
IV_MAX_AGE = 5
MIN_ELIGIBLE = 4
LEG_SIZE = 2
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "DIA", "GLD", "USO", "^VIX", "^VXN", "^VXD", "^GVZ", "^OVX"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spread: dict[str, float] = {}
        for etf, index in PAIRS:
            returns = prices[etf].dropna().pct_change().dropna()
            implied = prices[index].iloc[-IV_MAX_AGE:].dropna()
            if len(returns) < RV_WINDOW or implied.empty:
                continue
            realised_vol = float(returns.iloc[-RV_WINDOW:].std(ddof=1)) * math.sqrt(ANNUALISATION)
            value = realised_vol - float(implied.iloc[-1]) / 100.0
            if math.isfinite(value):
                spread[etf] = value

        target = {ticker: 0.0 for ticker in self.universe}
        if len(spread) < MIN_ELIGIBLE:
            return target

        # sorted() is stable and `spread` follows the ETF list, which settles ties.
        longs = sorted(spread, key=lambda t: spread[t])[:LEG_SIZE]
        rest = [t for t in spread if t not in longs]
        shorts = sorted(rest, key=lambda t: -spread[t])[:LEG_SIZE]

        for ticker in longs:
            target[ticker] = LEG_WEIGHT
        for ticker in shorts:
            target[ticker] = -LEG_WEIGHT
        return target
