"""12-1 momentum long-short on S&P 500 stocks (disposition-effect test).

Paper: Birru, J. (2015), "Confusion of Confusions: A Test of the Disposition
Effect and Momentum", Review of Financial Studies. doi:10.1093/rfs/hhv007

Rules (meta.json "rules"):
1. Decide on the last session of each month, using the adjusted daily closes of
   that day's S&P 500 members.
2. For each stock, compute the return from the close 252 sessions before the
   decision date to the close 21 sessions before it (12-1 momentum, skipping the
   latest month). Drop stocks with missing prices in that window.
3. Rank the stocks by this return. Go long the top quintile, equally weighted,
   with a total long weight of 1.0.
4. Short the bottom quintile, equally weighted, with a total short weight of
   -1.0, so gross exposure is 2.0 and net exposure is about 0.
5. Hold until the next month-end, then recompute the ranks and rebalance to the
   new target weights.

Implementation notes
* Positional lookbacks on the member price panel: the decision date is the last
  row (position -1), so "252 sessions before" is row -253 and "21 sessions
  before" is row -22. Momentum = P[t-21] / P[t-252] - 1.
* "Missing prices in that window" is read as: a stock needs a valid, positive
  close on every session from t-252 to t-21 inclusive (this also guarantees
  valid prices at both end points). Other stocks are skipped.
* Quintile size is floor(n / 5) with a minimum of 1, where n is the number of
  stocks with a valid momentum. If fewer than 50 stocks are valid (or the window
  is shorter than 253 rows), the strategy holds no position.
* Ties in momentum are broken deterministically by ticker.
* The engine's forced first decision (not a month-end) uses the same rule on
  the latest close.
* lookback = 260 sessions (253 rows are needed).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 252  # sessions before the decision date
FORMATION_END = 21     # sessions skipped before the decision date
QUANTILES = 5
MIN_STOCKS = 50
LONG_TOTAL = 1.0
SHORT_TOTAL = -1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION_START + 1:
            return {}
        window = prices.iloc[-(FORMATION_START + 1):-FORMATION_END]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < MIN_STOCKS:
            return {}

        mom = (window.iloc[-1] / window.iloc[0] - 1.0).astype(float)
        table = pd.DataFrame({"ticker": mom.index.astype(str), "ret": mom.to_numpy()})
        table = table.sort_values(["ret", "ticker"], ascending=[True, True], kind="mergesort")

        n = len(table)
        q = max(n // QUANTILES, 1)
        losers = table["ticker"].iloc[:q].tolist()
        winners = table["ticker"].iloc[-q:].tolist()

        out: dict[str, float] = {t: float(SHORT_TOTAL / q) for t in losers}
        for t in winners:
            out[t] = float(LONG_TOTAL / q)
        return out
