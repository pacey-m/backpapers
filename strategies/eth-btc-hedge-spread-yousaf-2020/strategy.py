"""ETH vs BTC rolling hedge-ratio spread.

Paper: Yousaf, I. and Ali, S. (2020), "The COVID-19 outbreak and high frequency
information transmission between major cryptocurrencies: Evidence from the
VAR-DCC-GARCH approach", Borsa Istanbul Review. doi:10.1016/j.bir.2020.10.003
(The paper does not trade this spread; the trading rule is our assumption.)

Rules (meta.json "rules"):
1. Each daily (UTC) decision, take daily simple returns of ETH-USD and BTC-USD
   over the last 30 sessions.
2. Hedge ratio h = cov(r_ETH, r_BTC) / var(r_BTC) over those 30 days, floored
   at 0 and capped at 1.
3. Compute each coin's cumulative return over the last 7 days.
4. Long-leg size L = 0.6 if ETH's 7-day return exceeds BTC's, otherwise L = 0.4.
5. Target weights: ETH-USD = +L and BTC-USD = -L*h. Gross exposure is at most
   1.2 and the rest is cash.
6. Rebalance to these targets every day. The first decision needs 31 days of
   history for both coins.

Implementation notes
* 31 closes give the 30 daily simple returns; lookback = 31 days (crypto runs
  on the 24/7 calendar, so a "day" is a UTC calendar day).
* cov and var both use ddof=1, so the ratio equals the OLS beta.
* The 7-day cumulative return is close[t] / close[t-7] - 1 (the last 8 closes).
* A tie in 7-day returns ("exceeds" is strict) gives L = 0.4.
* With fewer than 31 valid closes, any NaN or non-positive price, or a zero
  BTC return variance, the strategy holds no position ({}).
* Targets are re-sent every day as the rules say; no rebalance threshold.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG = "ETH-USD"
HEDGE = "BTC-USD"
RET_WINDOW = 30
MOM_WINDOW = 7
L_STRONG = 0.6
L_WEAK = 0.4
H_MIN = 0.0
H_MAX = 1.0


class Strategy(BaseStrategy):
    universe = ["ETH-USD", "BTC-USD"]
    rebalance = "D"
    lookback = RET_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices[[LONG, HEDGE]].iloc[-(RET_WINDOW + 1):]
        if len(window) < RET_WINDOW + 1:
            return {}
        values = window.to_numpy(dtype=float)
        if not np.all(np.isfinite(values)) or np.any(values <= 0.0):
            return {}

        rets = values[1:] / values[:-1] - 1.0
        r_eth, r_btc = rets[:, 0], rets[:, 1]
        var_btc = float(np.var(r_btc, ddof=1))
        if not np.isfinite(var_btc) or var_btc <= 0.0:
            return {}
        cov = float(np.cov(r_eth, r_btc, ddof=1)[0, 1])
        h = min(max(cov / var_btc, H_MIN), H_MAX)

        mom = values[-1] / values[-(MOM_WINDOW + 1)] - 1.0
        size = L_STRONG if mom[0] > mom[1] else L_WEAK

        w_eth = float(size)
        w_btc = float(-size * h)
        if not (np.isfinite(w_eth) and np.isfinite(w_btc)):
            return {}
        return {LONG: w_eth, HEDGE: w_btc}
