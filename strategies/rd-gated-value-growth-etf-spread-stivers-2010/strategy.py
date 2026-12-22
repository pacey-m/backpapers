"""Dispersion-gated value-minus-growth ETF spread.

Paper: Stivers, C. T. and Sun, L. (2010), "Cross-Sectional Return Dispersion
and Time Variation in Value and Momentum Premiums", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109010000384

Rules (meta.json "rules"):
1. Each session t, using the S&P 500 members on the decision date, take daily
   simple returns from adjusted closes over the last 273 sessions. Keep only
   members with complete data in that window.
2. Daily dispersion RD_t is the cross-sectional standard deviation of that
   day's returns across the kept members (equal-weighted, deviations from the
   equal-weighted mean return).
3. Signal level S_t is the mean of RD over the latest 21 sessions. Reference
   level M is the median of the 252 values of S over the 252 sessions ending at
   the decision date (S computed on a rolling basis for each of those days).
4. At each month-end session, if S_t > M, target weights are IWD +0.5 and
   IWF -0.5. Otherwise all weights are 0 (cash, no interest).
5. No other positions. The SP500 columns are never traded (weight 0). Weights
   are held until the next month-end. The strategy is expected to be flat
   roughly half of the time.

Implementation notes
* lookback = 274 closes give 273 daily returns; rolling 21-session means of RD
  give 253 values of S, of which the last 252 (ending at t) set the median M.
* The member set is today's S&P 500 columns (everything except IWD and IWF);
  a member is kept only if it has a finite return on all 273 days. The same
  member set is used for every day of the window.
* The cross-sectional standard deviation is the population one (ddof=0),
  i.e. the root mean squared deviation from the equal-weighted mean return.
* With fewer than 274 rows or fewer than 2 complete members, hold nothing.
* The rule is applied at every decision, including the engine's forced first
  decision (not a month-end).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RET_WINDOW = 273
SIGNAL_WINDOW = 21
MEDIAN_WINDOW = 252
LONG = "IWD"
SHORT = "IWF"
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "IWD", "IWF"]
    rebalance = "M"
    lookback = RET_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {LONG: 0.0, SHORT: 0.0}
        if len(prices) < RET_WINDOW + 1:
            return flat

        members = [c for c in prices.columns if c not in (LONG, SHORT)]
        closes = prices[members].iloc[-(RET_WINDOW + 1):]
        rets = closes.pct_change().iloc[1:].replace([np.inf, -np.inf], np.nan)
        rets = rets.dropna(axis=1, how="any")
        if rets.shape[1] < 2:
            return flat

        rd = rets.std(axis=1, ddof=0)
        s = rd.rolling(SIGNAL_WINDOW).mean().dropna()
        if len(s) < MEDIAN_WINDOW:
            return flat

        s_t = float(s.iloc[-1])
        m = float(s.iloc[-MEDIAN_WINDOW:].median())
        if np.isfinite(s_t) and np.isfinite(m) and s_t > m:
            return {LONG: LEG, SHORT: -LEG}
        return flat
