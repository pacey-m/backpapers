"""Dispersion- and VIX-gated long-short stock portfolio.

Paper: Gorman, L. R., Sapra, S. G. and Weigand, R. A. (2010), "The
Cross-Sectional Dispersion of Stock Returns, Alpha, and the Information
Ratio", The Journal of Investing 19(3), 113-127. doi:10.3905/joi.2010.19.3.113

Rules (meta.json "rules"):
1. Decide at each month-end. Universe: the S&P 500 members on that date, using
   adjusted daily closes.
2. Dispersion signal: for each of the last 250 sessions, compute the
   cross-sectional standard deviation of 1-day returns across current members.
   D_now is the mean of this series over the last 21 sessions. D_med is the
   median of the 21-session rolling means over the previous 250 sessions.
3. VIX signal: V_now is the mean of ^VIX closes over the last 5 sessions.
   V_med is the median of ^VIX closes over the last 250 sessions.
4. Active regime if D_now > D_med OR V_now > V_med. Otherwise hold cash (all
   weights 0). Expected to be active about 60-70% of months.
5. When active, rank members by 6-1 momentum: the return from 126 sessions ago
   to 21 sessions ago. Drop stocks with missing data.
6. Go long the top quintile at equal weights summing to +0.5, and short the
   bottom quintile at equal weights summing to -0.5. Gross exposure is 1.0 and
   the book is dollar-neutral.
7. ^VIX always has weight 0. Hold until the next month-end decision.

Implementation notes
* Stocks are every column of ``prices`` except ^VIX (the day's members). Daily
  returns are close / previous close - 1 per stock; the cross-sectional std
  (ddof=1) skips stocks without a price that day. Non-finite returns are NaN.
* Rules 2 is read so that each of the 250 rolling means has a full 21-session
  window (as the extraction notes ask: 250 + 21 sessions of history). D_now is
  the latest 21-session rolling mean; D_med is the median of the 250 rolling
  means ending at the decision date (the current one included). This needs
  271 price rows; with less history the strategy holds cash.
* ^VIX is aligned by date (same index); V_now / V_med use its last 5 / 250
  non-missing closes. Too little VIX history means cash.
* Momentum = close 21 sessions ago / close 126 sessions ago - 1; stocks with
  either price missing are dropped. With fewer than 50 valid stocks the
  strategy holds cash (extraction notes).
* A quintile is floor(n / 5) stocks. Ties are broken by ticker (alphabetical)
  so the selection is deterministic.
* Cash is returned as an empty dict (every position closed; ^VIX weight 0).
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
DISP_WINDOW = 21
MEDIAN_WINDOW = 250
VIX_NOW = 5
MOM_START = 126
MOM_END = 21
MIN_STOCKS = 50
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", VIX]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MEDIAN_WINDOW + DISP_WINDOW or VIX not in prices.columns:
            return {}

        stocks = prices.drop(columns=[VIX])
        rets = (stocks / stocks.shift(1) - 1.0).replace([np.inf, -np.inf], np.nan)

        # Dispersion gate
        disp = rets.std(axis=1, ddof=1)
        roll = disp.rolling(DISP_WINDOW).mean().iloc[-MEDIAN_WINDOW:]
        if roll.isna().any():
            return {}
        d_now = float(roll.iloc[-1])
        d_med = float(roll.median())

        # VIX gate
        vix = prices[VIX].dropna()
        if len(vix) < MEDIAN_WINDOW:
            return {}
        v_now = float(vix.iloc[-VIX_NOW:].mean())
        v_med = float(vix.iloc[-MEDIAN_WINDOW:].median())

        if not (d_now > d_med or v_now > v_med):
            return {}

        # 6-1 momentum
        mom = (stocks.iloc[-1 - MOM_END] / stocks.iloc[-1 - MOM_START] - 1.0)
        mom = mom.replace([np.inf, -np.inf], np.nan).dropna()
        if len(mom) < MIN_STOCKS:
            return {}
        n = len(mom) // 5
        if n < 1:
            return {}

        ranked = pd.DataFrame({"ticker": mom.index.astype(str), "mom": mom.to_numpy()})
        top = ranked.sort_values(["mom", "ticker"], ascending=[False, True]).iloc[:n]
        bottom = ranked.sort_values(["mom", "ticker"], ascending=[True, True]).iloc[:n]

        out: dict[str, float] = {}
        for t in top["ticker"]:
            out[t] = SIDE_WEIGHT / n
        for t in bottom["ticker"]:
            out[t] = -SIDE_WEIGHT / n
        return out
