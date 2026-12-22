"""10-day moving-average timing on high-volatility stocks (S&P 500).

Paper: Ahmad, M. I., Guohui, W., Rafiq, M. Y., Hasan, M., Chohan, A.-U.-H. and
Sattar, A. (2017), "Assesing Performance of Moving Average Investment Timing
Strategy Over the UK Stock Market", The Journal of Developing Areas.
doi:10.1353/jda.2017.0077

Rules (meta.json "rules"):
1. Each trading day t, take the S&P 500 members on that date and compute each
   stock's volatility as the standard deviation of daily returns over the last
   60 sessions. Skip stocks with missing data.
2. Form the high-volatility quintile: the 20% of stocks with the highest
   volatility. Call its size N.
3. For each stock in the quintile, compute the 10-day simple moving average of
   closes (the last 10 closes including today).
4. A stock is held if its close today is above its 10-day moving average;
   otherwise it gets no weight.
5. Each quintile stock has a slot of 1/N of NAV. A held stock gets weight 1/N
   and a non-held stock gets 0, so the unused slots stay in cash. Cash earns
   nothing.
6. All weights are long-only, so gross exposure is at most 1. The portfolio is
   rebalanced daily, and trades fill at the next session's close.
7. Expect to be out of a stock roughly 35-45% of the time, so the average
   invested fraction is about 55-65%.

Implementation notes
* The columns of ``prices`` are the index members on the decision date.
* A stock is eligible only if its last 61 closes are all valid (positive and
  not NaN), giving 60 daily returns; others are skipped. Volatility is the
  sample standard deviation (ddof=1) of those 60 simple returns.
* Quintile size N = floor(20% of eligible stocks), with a minimum of 1 (the
  simplest reading of "the 20% of stocks"). Ties in volatility are broken
  by ticker so the selection is deterministic.
* The full target weights are returned every day (daily rebalance, as the
  rules say), so held positions are reset to 1/N each session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
MA_WINDOW = 10
QUINTILE = 0.20


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < VOL_WINDOW + 1:
            return {}
        window = prices.iloc[-(VOL_WINDOW + 1):]
        eligible = (window.notna() & (window > 0)).all()
        window = window.loc[:, eligible]
        if window.shape[1] == 0:
            return {}

        rets = (window / window.shift(1) - 1.0).iloc[1:]
        vol = rets.std(ddof=1)
        vol = vol[vol.notna() & (vol.abs() != math.inf)]
        if len(vol) == 0:
            return {}

        n = max(1, int(math.floor(QUINTILE * len(vol))))
        ranked = sorted(
            ((str(t), float(v)) for t, v in vol.items()),
            key=lambda kv: (-kv[1], kv[0]),
        )
        quintile = [t for t, _ in ranked[:n]]

        close = window.iloc[-1]
        sma = window.iloc[-MA_WINDOW:].mean()
        slot = 1.0 / n
        return {t: slot for t in quintile if float(close[t]) > float(sma[t])}
