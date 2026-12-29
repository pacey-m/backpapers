"""Five-day cross-sectional short-term reversal.

Paper: Chen, Y., Kelly, B. T. and Xiu, D. (2026), "Expected Returns and Large
Language Models", SSRN 4416687 (doi:10.2139/ssrn.4416687), arXiv:2612.17923.
This is the paper's price-only reversal comparison (Table 13), not its news
signal.

Rules (meta.json "rules"):
1. Universe: on each daily decision date, take the S&P 500 members as of that
   date (the paper uses all NYSE, AMEX and Nasdaq common stocks).
2. Signal: for each stock, compute the cumulative return over the past five
   sessions, close[t] / close[t-5] - 1, from adjusted closes up to and including
   the decision date (close-to-close with no skipped day is our choice). Exclude
   stocks missing either of these two prices.
3. Sort the eligible stocks on the signal into quintiles (N // 5 stocks in each
   extreme group, our choice). Go long the quintile with the lowest five-day
   return and short the quintile with the highest.
4. Weight stocks equally within each side: the long side sums to +100% of NAV
   and the short side to -100% (gross exposure 200%, net zero). All other stocks
   have zero weight.
5. Re-sort and rebalance to these target weights every session, so each
   portfolio is held for one day. The engine executes at the next session's
   close.

Implementation notes
* lookback = 6 rows: close[t] is the last row and close[t-5] the first. Missing
  prices are not forward-filled.
* Ties are broken by ticker: the signal is ordered by ticker and then stably
  sorted by return. The long side is the first k names and the short side the
  last k, with k = N // 5.
* With fewer than 5 eligible stocks, all weights are zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_SESSIONS = 5
N_GROUPS = 5
SIDE_EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = RETURN_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < RETURN_SESSIONS + 1:
            return {}

        signal = prices.iloc[-1] / prices.iloc[-1 - RETURN_SESSIONS] - 1.0
        signal = signal[np.isfinite(signal)].sort_index().sort_values(kind="stable")

        k = len(signal) // N_GROUPS
        if k == 0:
            return {}

        weight = SIDE_EXPOSURE / k
        longs = {ticker: weight for ticker in signal.index[:k]}
        shorts = {ticker: -weight for ticker in signal.index[-k:]}
        return {**longs, **shorts}
