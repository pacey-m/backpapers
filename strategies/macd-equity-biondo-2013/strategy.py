"""Daily MACD long/short on US, UK, German and Italian equities.

Paper: Biondo, A. E., Pluchino, A., Rapisarda, A. and Helbing, D. (2013), "Are
Random Trading Strategies More Successful than Technical Ones?", PLoS ONE.
doi:10.1371/journal.pone.0068344

Rules (meta.json "rules"):
1. Trade four ETFs, SPY, EWU, EWG and EWI, as proxies for the S&P 500, FTSE UK,
   DAX and FTSE MIB indexes. Each is treated separately with the same rule.
2. For each ETF, on each session t, compute the MACD line as the 12-day
   exponential moving average of daily adjusted closes minus the 26-day
   exponential moving average of daily adjusted closes.
3. Each x-day exponential moving average uses weight w = 2/(x+1) and the
   recursion EMA(t) = EMA(t-1) + w * (I(t) - EMA(t-1)), where I(t) is the close.
   It is seeded with the simple average of the first x values available in the
   price window (our choice of exact seed).
4. Compute the signal line as the 9-day exponential moving average of the MACD
   line, with the same recursion and seeding.
5. If MACD minus the signal line is above zero the forecast is bullish, so hold
   the ETF long. If it is below zero the forecast is bearish, so hold it short
   (turning the forecast into a long or short position is our choice). If it is
   exactly zero, hold no position in that ETF (our choice).
6. Each ETF has a weight of 25% of NAV, positive or negative, giving gross
   exposure of at most 100% (our choice).
7. Recompute the signals and set the weights at every daily close. There are no
   other filters, stops or volatility scaling.

Implementation notes
* The EMAs run over the whole price window (lookback = 700 sessions), so the
  choice of seed has a negligible effect.
* Missing prices are dropped separately for each ETF before computing.
* The signal line is seeded with the mean of the first 9 valid MACD values
  (those from the 26th close onwards).
* An ETF with fewer than 35 valid closes gets weight 0. The other ETFs keep
  their 25% weight.
* The full target weights are returned every session, so positions are reset to
  +/-25% daily.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_DAYS = 12
SLOW_DAYS = 26
SIGNAL_DAYS = 9
MIN_CLOSES = 35
SLICE = 0.25


def _ema(values: pd.Series, days: int) -> pd.Series:
    """EMA seeded with the simple mean of the first ``days`` values.

    The result starts at the ``days``-th observation. With ``adjust=False``,
    pandas applies EMA(t) = EMA(t-1) + w * (I(t) - EMA(t-1)) from the seed.
    """
    seeded = values.iloc[days - 1:].copy()
    seeded.iloc[0] = values.iloc[:days].mean()
    return seeded.ewm(alpha=2.0 / (days + 1), adjust=False).mean()


class Strategy(BaseStrategy):
    universe = ["SPY", "EWU", "EWG", "EWI"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for ticker in self.universe:
            close = prices[ticker].dropna()
            if len(close) < MIN_CLOSES:
                targets[ticker] = 0.0
                continue

            macd = (_ema(close, FAST_DAYS) - _ema(close, SLOW_DAYS)).dropna()
            signal = _ema(macd, SIGNAL_DAYS)
            gap = float(macd.iloc[-1] - signal.iloc[-1])

            if gap > 0.0:
                targets[ticker] = SLICE
            elif gap < 0.0:
                targets[ticker] = -SLICE
            else:
                targets[ticker] = 0.0
        return targets
