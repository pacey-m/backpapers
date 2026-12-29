"""Weekly MACD crossover on seven major currency pairs.

Paper: Коновалова, М. Е., Кузьмина, О. Ю., Лоторева, Н. Н., Кшнякина, М. С. and
Слесаренко, Е. В. (2026), "Evaluating the Effectiveness of Speculative Strategies
Used by Retail Investors in the Forex Market", Economics and Innovation
Management 4(39), 66-75. doi:10.26730/2587-5574-2026-4-66-75

Rules (meta.json "rules"):
1. Trade seven currency pairs: EUR_USD, GBP_USD, USD_JPY, USD_CAD, AUD_USD,
   USD_CHF and NZD_USD. Gold is not traded.
2. Decide at the last session of each week. Build a weekly close series for each
   pair from the last daily close of each week in the available history,
   including the current week.
3. On the weekly closes, compute the MACD line as the 12-week exponential moving
   average minus the 26-week exponential moving average (smoothing 2/(n+1)).
   Compute the signal line as the 9-week simple moving average of the MACD line,
   as in MetaTrader 5's built-in indicator (the 12/26/9 settings and the
   signal-line type are our choice for MACD).
4. For each pair, be long the pair if the MACD line is above the signal line and
   short if it is below; if they are exactly equal, hold no position in that
   pair. There are no stops, profit targets or filters (our choice).
5. Give each pair an absolute weight of 1/7 of NAV (+1/7 long, -1/7 short), so
   gross exposure is at most 1, and reset to these weights at each weekly
   rebalance (our choice).

Implementation notes
* A week is a calendar week ending on Sunday. Each pair's missing values are
  dropped before its weekly closes are taken.
* "Available history" is the window passed by the engine: lookback = 700
  weekdays, about 140 weekly closes.
* The EMAs are recursive (adjust=False), seeded with the first weekly close in
  the window.
* A pair with fewer than 35 weekly closes (26 for the slow average plus 9 for
  the signal line) gets weight 0. The other pairs keep their 1/7 weights.
* The engine's forced initial decision may fall mid-week. There the latest close
  stands in for the current week's close.
* The signal uses spot rates only. Carry is not part of it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_WEEKS = 12
SLOW_WEEKS = 26
SIGNAL_WEEKS = 9
MIN_WEEKS = 35
PAIR_WEIGHT = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY", "USD_CAD", "AUD_USD", "USD_CHF", "NZD_USD"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {pair: self._position(prices[pair]) for pair in self.universe}

    @staticmethod
    def _position(daily: pd.Series) -> float:
        closes = daily.dropna()
        weekly = closes.groupby(closes.index.to_period("W-SUN")).last()
        if len(weekly) < MIN_WEEKS:
            return 0.0
        fast = weekly.ewm(span=FAST_WEEKS, adjust=False).mean()
        slow = weekly.ewm(span=SLOW_WEEKS, adjust=False).mean()
        macd = fast - slow
        signal = macd.rolling(SIGNAL_WEEKS).mean()
        if macd.iloc[-1] > signal.iloc[-1]:
            return PAIR_WEIGHT
        if macd.iloc[-1] < signal.iloc[-1]:
            return -PAIR_WEIGHT
        return 0.0
