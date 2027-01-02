"""10/20-day moving average crossover on the dollar against the euro and the yen.

Paper: Fiess, N. M. and MacDonald, R. R. (1999), "Technical Analysis in the
Foreign Exchange Market: A Cointegration-Based Approach", Multinational Finance
Journal 3(3), 147-172. doi:10.17578/3-3-1

Rules (meta.json "rules"):
1. Trade two series, each quoted as the price of one US dollar: dollar-yen is the
   USD_JPY close, and the dollar against the euro (standing in for the German
   mark) is 1 divided by the EUR_USD close.
2. At every daily close, compute for each series the simple average (our choice
   of average type) of the last 10 closes and of the last 20 closes, both
   including the current one. If the 10-day average is above the 20-day average,
   the position for that series is long the dollar.
3. If the 10-day average is below the 20-day average, the position for that
   series is short the dollar.
4. There is no neutral state, filter or stop: each series is always long or short
   the dollar and reverses only when the order of the two averages changes. If
   the two averages are exactly equal, keep the previous position (our choice);
   before any position exists, stay flat in that series (our choice).
5. Each series gets a fixed 50% of NAV in notional terms (equal split is our
   choice). Long dollar means USD_JPY weight +0.5 and EUR_USD weight -0.5; short
   dollar means USD_JPY weight -0.5 and EUR_USD weight +0.5.

Implementation notes
* The euro series is inverted (1 / EUR_USD) before it is averaged.
* Each pair uses its last 20 available closes (missing values dropped per pair).
  With fewer than 20, the previous position is kept (flat if there is none).
* The previous position is the sign of the holding in ctx.holdings.
* Nothing is traded (None) on days when neither pair's side changes. When either
  side changes, both target weights are sent, which also resets the other pair
  to 50% of NAV.
* The averages count as equal within floating-point rounding (relative 1e-12).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_DAYS = 10
SLOW_DAYS = 20
SLICE = 0.5
# Sign of the pair's weight when long the dollar.
DOLLAR_SIGN = {"EUR_USD": -1, "USD_JPY": 1}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        targets: dict[str, float] = {}
        changed = False
        for pair, dollar_sign in DOLLAR_SIGN.items():
            held = ctx.holdings.get(pair, 0.0)
            # +1 = long the dollar, -1 = short the dollar, 0 = flat.
            previous = dollar_sign * ((held > 0.0) - (held < 0.0))
            side = self._side(prices[pair].dropna(), pair, previous)
            changed = changed or side != previous
            targets[pair] = float(SLICE * side * dollar_sign)
        return targets if changed else None

    def _side(self, closes: pd.Series, pair: str, previous: int) -> int:
        if len(closes) < SLOW_DAYS:
            return previous
        recent = closes.iloc[-SLOW_DAYS:].to_numpy(dtype=float)
        # Quote both series as the price of one dollar.
        dollar = 1.0 / recent if pair == "EUR_USD" else recent
        fast = float(dollar[-FAST_DAYS:].mean())
        slow = float(dollar.mean())
        if math.isclose(fast, slow, rel_tol=1e-12):
            return previous
        return 1 if fast > slow else -1
