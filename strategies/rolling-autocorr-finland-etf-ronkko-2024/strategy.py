"""Rolling autocorrelation adaptive rule on the Finland ETF (EFNL).

Paper: Rönkkö, M., Holmi, J., Niskanen, M. and Mättö, M. (2024), "The adaptive
markets hypothesis: Insights into small stock market efficiency", Applied
Economics. doi:10.1080/00036846.2024.2326039

Rules (meta.json "rules"):
1. On each session close t, compute the daily simple returns of EFNL over the
   last 250 sessions, up to and including t.
2. Compute rho, the lag-1 autocorrelation of those returns (the correlation
   between r(k) and r(k-1) over the window).
3. Let r_t be the return of EFNL on day t. If |rho| < 0.05, or r_t is exactly 0,
   the target weight is 0.
4. Otherwise the target weight is +1 if sign(rho)*sign(r_t) > 0, and -1 if it is
   < 0. This means follow the last day's move when rho > 0 and fade it when
   rho < 0.
5. The position is re-evaluated every day (rebalance D). Execution is at the
   next session close per the engine. The weight is always 0, +1 or -1, so
   absolute exposure never exceeds 1, and the remaining capital is cash.

Implementation notes
* rho is pandas Series.autocorr(lag=1) on the 250 most recent daily returns
  (the last of which is r_t), as specified by the extraction step.
* With fewer than 252 sessions of prices in the window the weight is 0 (the
  extraction step's rule). lookback = 260 always provides enough history.
* A NaN rho (e.g. constant returns) or a NaN r_t is treated as "no position".
* The target weight is returned every session, so the engine re-sets the
  position to exactly 0, +1 or -1 each day, as rule 5 describes.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EFNL"
WINDOW = 250
MIN_SESSIONS = 252
THRESHOLD = 0.05


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if len(close) < MIN_SESSIONS:
            return {TICKER: 0.0}

        returns = close.pct_change().iloc[-WINDOW:]
        rho = float(returns.autocorr(lag=1))
        r_t = float(returns.iloc[-1])

        if math.isnan(rho) or math.isnan(r_t):
            return {TICKER: 0.0}
        if abs(rho) < THRESHOLD or r_t == 0.0:
            return {TICKER: 0.0}

        direction = (1.0 if rho > 0 else -1.0) * (1.0 if r_t > 0 else -1.0)
        return {TICKER: float(direction)}
