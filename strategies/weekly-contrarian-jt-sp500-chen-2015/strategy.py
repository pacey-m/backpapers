"""Weekly contrarian winner-minus-loser strategy (S&P 500).

Paper: Chen, Q., Hua, X. and Jiang, Y. (2015), "Contrarian strategy and herding
behaviour in the Chinese stock market", European Journal of Finance.
doi:10.1080/1351847x.2015.1071715

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, using adjusted daily
   closes.
2. Decision date: the last session of each week.
3. Formation signal: each stock's total return over the last 20 sessions (about
   4 weeks), ending on the decision date. Skip stocks with missing prices in
   that window.
4. Rank the stocks by that return. Go long the bottom decile (losers) with equal
   weights summing to +0.5, and short the top decile (winners) with equal
   weights summing to -0.5.
5. Gross exposure is 1.0 and net exposure is zero. Hold for one week, then
   re-form the portfolio at the next weekly decision date.
6. No stop-losses and no cash yield on the uninvested part.

Implementation notes
* The 20-session return uses the last 21 closes: close(t) / close(t-20) - 1.
  A stock is skipped if any of those 21 closes is missing or not positive.
* Each leg holds n = max(1, floor(0.1 * N)) stocks, where N is the number of
  stocks with a valid return; weights are +0.5/n (losers) and -0.5/n (winners).
* Following the extraction notes, the portfolio is empty (all cash) if fewer
  than 30 stocks have a valid return, a safeguard that never binds with ~500
  S&P 500 members.
* Ties in the ranking are broken by ticker (alphabetical), via a stable sort
  on the ticker-sorted returns, so the output is deterministic.
* The engine's forced first decision is not a week-end; it forms the portfolio
  the same way from the latest 21 closes.
* The full portfolio is re-sent every week (stocks leaving a decile go to 0).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 20      # sessions in the formation return
DECILE = 0.10
LEG_GROSS = 0.5
MIN_STOCKS = 30


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < MIN_STOCKS:
            return {}

        ret = window.iloc[-1] / window.iloc[0] - 1.0
        ret = ret.sort_index().sort_values(kind="mergesort")
        n_valid = len(ret)
        if n_valid < MIN_STOCKS:
            return {}

        n = max(1, int(math.floor(DECILE * n_valid)))
        losers = ret.index[:n]
        winners = ret.index[-n:]

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = LEG_GROSS / n
        for t in winners:
            out[str(t)] = -LEG_GROSS / n
        return out
