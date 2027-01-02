"""Weekly MACD signal-line crossover on major currency pairs.

Paper: Коновалова, М.Е., Кузьмина, О.Ю., Лоторева, Н. Н., Кшнякина, М. С. and
Слесаренко, Е.В. (2026), "Evaluating the Effectiveness of Speculative Strategies
Used by Retail Investors in the Forex Market", Economics and Innovation
Management 4(39), 66-75. doi:10.26730/2587-5574-2026-4-66-75

Rules (meta.json "rules"):
1. Trade seven currency pairs: EUR_USD, GBP_USD, USD_JPY, USD_CAD, AUD_USD,
   USD_CHF and NZD_USD. Decide on the last session of each week and trade at the
   next session's close.
2. For each pair, build a series of weekly closes: the last daily close of each
   week, using all history available up to and including the decision date.
3. MACD line = 12-week exponential moving average of the weekly closes minus the
   26-week one (smoothing factor 2/(n+1), each average started at the first
   available weekly close). The 12 and 26 settings are the standard ones (our
   choice).
4. Signal line = simple average of the latest 9 weekly values of the MACD line,
   as in MetaTrader 5's built-in MACD indicator (our choice).
5. If the MACD line is above the signal line, the pair's position is long; if
   below, short; if exactly equal, or if fewer than 35 weekly closes exist, flat
   (our choice). The position is therefore reversed when the two lines cross.
6. Each pair has a fixed weight of one seventh of NAV, positive when long and
   negative when short, so gross exposure is at most 100% (our choice). No stops,
   take-profits or filters are applied (our choice).

Implementation notes
* expanding = True: the averages use every close since the history begins.
  lookback = 180 weekdays covers the 35 weekly closes the first decision needs.
* Weeks are calendar (ISO, Monday to Sunday) weeks. A week's close is its last
  non-missing daily close. The decision date's week is included. (On the
  engine's forced first decision, which may fall mid-week, the latest close
  stands in for that week's close.)
* "Exactly equal" allows for floating-point noise: a gap of at most 1e-12 times
  the latest price counts as equal.
* The position depends only on which line is higher now, so no memory of past
  crossovers is needed. All seven target weights are returned on every call.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_WEEKS = 12
SLOW_WEEKS = 26
SIGNAL_WEEKS = 9
MIN_WEEKS = 35
SLICE = 1.0 / 7.0
TOLERANCE = 1e-12


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY", "USD_CAD", "AUD_USD", "USD_CHF", "NZD_USD"]
    rebalance = "W"
    lookback = 180
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.groupby(prices.index.to_period("W")).last()
        target: dict[str, float] = {}
        for pair in self.universe:
            closes = weekly[pair].dropna()
            if len(closes) < MIN_WEEKS:
                target[pair] = 0.0
                continue
            fast = closes.ewm(span=FAST_WEEKS, adjust=False).mean()
            slow = closes.ewm(span=SLOW_WEEKS, adjust=False).mean()
            macd = fast - slow
            signal = macd.iloc[-SIGNAL_WEEKS:].mean()
            gap = float(macd.iloc[-1] - signal)
            noise = TOLERANCE * abs(float(closes.iloc[-1]))
            if gap > noise:
                target[pair] = SLICE
            elif gap < -noise:
                target[pair] = -SLICE
            else:
                target[pair] = 0.0
        return target
