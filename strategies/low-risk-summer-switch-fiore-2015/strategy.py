"""Low-risk stocks in summer, high-risk stocks in winter (seasonal risk switch).

Paper: Fiore, C. and Saha, A. (2015), "A Tale of Two Anomalies: Higher Returns
of Low-Risk Stocks and Return Seasonality", Financial Review.
doi:10.1111/fire.12066

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Rebalance on the last
   session of each month.
2. At each month-end, compute each stock's realised volatility as the standard
   deviation of daily returns over the previous 126 sessions; require at least
   100 valid returns, drop stocks with missing data.
3. Rank stocks by volatility; the low-risk group is the lowest quintile and the
   high-risk group is the highest quintile.
4. Season is set by the month of the decision date, which determines the
   holding month: if the next month is May, June, July, August, September or
   October (decision date in April to September), go long the low-risk quintile
   (total +0.5, equal weights) and short the high-risk quintile (total -0.5,
   equal weights).
5. If the next month is November to April (decision date in October to March),
   go long the high-risk quintile (+0.5 total) and short the low-risk quintile
   (-0.5 total).
6. Gross exposure is 1.0, net zero. Positions are held until the next
   month-end rebalance.

Implementation notes
* The 126 daily returns are the ones ending at the decision date's close
  (127 prices). Returns are p_t / p_{t-1} - 1; a return is invalid (NaN) when
  either price is missing. Stocks with fewer than 100 valid returns, or without
  a finite volatility, are dropped. Volatility is the sample standard deviation
  (ddof=1) of the valid returns.
* Quintile size is floor(N / 5) of the eligible stocks N. Ties in volatility
  are broken by ticker (alphabetical) so the result is deterministic.
* Holding month = decision month + 1 (December wraps to January); summer if the
  holding month is 5..10. The engine's forced first decision (not a month-end)
  uses its own calendar month in the same way.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 126
MIN_RETURNS = 100
QUINTILE = 5
LEG_WEIGHT = 0.5
SUMMER_MONTHS = {5, 6, 7, 8, 9, 10}


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)

        valid = rets.notna().sum()
        vol = rets.std(ddof=1)
        eligible = (valid >= MIN_RETURNS) & np.isfinite(vol) & prices.iloc[-1].notna()
        vol = vol[eligible]

        k = len(vol) // QUINTILE
        if k == 0:
            return {}

        tickers = np.array([str(t) for t in vol.index])
        order = np.lexsort((tickers, vol.to_numpy(dtype=float)))
        ranked = [vol.index[i] for i in order]
        low_risk = ranked[:k]
        high_risk = ranked[-k:]

        holding_month = ctx.date.month % 12 + 1
        if holding_month in SUMMER_MONTHS:
            longs, shorts = low_risk, high_risk
        else:
            longs, shorts = high_risk, low_risk

        w = LEG_WEIGHT / k
        out: dict[str, float] = {t: float(w) for t in longs}
        out.update({t: float(-w) for t in shorts})
        return out
