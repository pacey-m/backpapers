"""Quintile winner-minus-loser momentum on S&P 500 stocks.

Paper: Aslan, S. and Sezgin Alp, O. (2026), "Borsa Istanbul Hisse Senedi
Piyasasinda Momentum ve Zitlik Stratejilerinin Kriz Donemlerinde Incelenmesi",
Journal of Business Research - Turk. doi:10.20491/isarder.2026.2331

Rules (meta.json "rules"):
1. At each month-end, using adjusted daily closes of that day's S&P 500 members,
   compute each stock's total return over the past 126 sessions (about 6
   months). Do not skip the latest month.
2. Drop stocks with missing data in the window. Rank the rest by that return.
3. Winners are the top 20% of stocks; losers are the bottom 20%.
4. Set equal weights: each winner gets +0.5/N_w and each loser gets -0.5/N_l,
   where N_w and N_l are the counts in each group. Net exposure is zero and
   gross exposure is 1.0.
5. All other stocks get weight 0. Rebalance fully at each month-end (a holding
   period of about 1 month, with overlapping 6-month formation windows).

Implementation notes
* Return = close_t / close_{t-126} - 1 over the last 127 rows of ``prices``
  (adjusted closes, so dividends are included: a total return).
* "Missing data in the window" means any NaN in those 127 rows; such stocks
  are dropped. Stocks with a non-positive starting price are dropped too.
* Group size n = floor(0.2 * number of valid stocks), at least 1; the same n is
  used for winners and losers. If there are too few stocks for two disjoint
  groups, the portfolio is flat.
* Ties are broken deterministically: stocks are sorted by return, then by
  ticker.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 126
QUANTILE = 0.20
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = FORMATION + 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        complete = window.columns[window.notna().all(axis=0).to_numpy()]
        start = window[complete].iloc[0]
        end = window[complete].iloc[-1]
        valid = start.index[(start > 0.0).to_numpy()]
        rets = (end[valid] / start[valid] - 1.0).dropna()
        rets = rets[rets.abs() < math.inf]

        count = len(rets)
        n = max(1, int(math.floor(QUANTILE * count)))
        if 2 * n > count:
            return {}

        frame = pd.DataFrame({"ticker": rets.index.astype(str), "ret": rets.to_numpy()})
        ordered = frame.sort_values(["ret", "ticker"], kind="mergesort")["ticker"].tolist()
        losers = ordered[:n]
        winners = ordered[-n:]

        out: dict[str, float] = {}
        for t in winners:
            out[t] = float(SIDE_GROSS / n)
        for t in losers:
            out[t] = float(-SIDE_GROSS / n)
        return out
