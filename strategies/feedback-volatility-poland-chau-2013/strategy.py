"""Volatility-conditioned feedback trading on the Poland ETF (EPOL).

Paper: Chau, F., Dosmukhambetova, G. B. and Kallinterakis, V. (2013),
"International Financial Reporting Standards and noise trading: Evidence from
central and eastern European countries", Journal of Applied Accounting
Research. doi:10.1108/09675421311282531

Rules (meta.json "rules"):
1. Each session, compute EPOL's daily close-to-close return r_t and the realised
   volatility V_t, the standard deviation of the last 20 daily returns.
2. Compute the median of V over the previous 250 sessions (the series of V_t
   values, including today's). Require at least 270 sessions of history; before
   that, hold cash.
3. If V_t is at or below that median (low-volatility state), set the target
   weight to +1.0 if r_t > 0 and -1.0 if r_t < 0 (continuation). A zero return
   gives weight 0.
4. If V_t is above that median (high-volatility state), set the target weight
   to -1.0 if r_t > 0 and +1.0 if r_t < 0 (reversal).
5. Rebalance daily. Positions are never larger than 100% of NAV in absolute
   value, and unused capital stays in cash.
6. The strategy is long or short at all times except when the last return is
   exactly zero.

Implementation notes
* Returns are simple returns of adjusted closes. V_t is the rolling sample
  standard deviation (pandas default, ddof=1) of the last 20 daily returns; it
  is not annualised (annualising would not change the median comparison).
* 270 prices give 269 returns, enough for 250 values of V (each needing 20
  returns). With fewer than 270 rows, or any NaN in the inputs, the strategy
  holds cash.
* "Rebalance daily" is read literally: the target weight is returned every
  session, so a held position is reset to exactly +/-100% of NAV each day.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EPOL"
VOL_WINDOW = 20
MEDIAN_WINDOW = 250
MIN_HISTORY = 270
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        if len(close) < MIN_HISTORY:
            return {TICKER: 0.0}

        returns = close.pct_change()
        vol = returns.rolling(VOL_WINDOW).std()
        recent_vol = vol.iloc[-MEDIAN_WINDOW:]
        if recent_vol.isna().any():
            return {TICKER: 0.0}

        r_t = float(returns.iloc[-1])
        v_t = float(vol.iloc[-1])
        median_v = float(recent_vol.median())
        if not (math.isfinite(r_t) and math.isfinite(v_t) and math.isfinite(median_v)):
            return {TICKER: 0.0}

        if r_t > 0.0:
            sign = 1.0
        elif r_t < 0.0:
            sign = -1.0
        else:
            return {TICKER: 0.0}

        if v_t <= median_v:
            return {TICKER: WEIGHT * sign}   # low volatility: continuation
        return {TICKER: -WEIGHT * sign}      # high volatility: reversal
