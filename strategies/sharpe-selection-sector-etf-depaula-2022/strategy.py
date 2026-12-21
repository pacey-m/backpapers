"""Trailing Sharpe-ratio selection applied to sector ETFs (long-short).

Paper: de Paula, J. S. and Iquiapaza, R. A. (2022), "Investment fund selection
techniques from the perspective of Brazilian pension funds", Revista
Contabilidade & Financas. doi:10.1590/1808-057x202113250

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY.
2. At each month-end, compute for each ETF the Sharpe ratio over the last 252
   sessions: mean daily simple return divided by the standard deviation of
   daily returns. The risk-free rate is ignored (assumed 0).
3. Rank the ETFs by this Sharpe ratio.
4. Go long the top 3 ETFs with weight +1/3 each and short the bottom 3 with
   weight -1/3 each. The other three get 0. Gross exposure is 2 and net
   exposure is 0.
5. Hold until the next month-end rebalance.

Implementation notes
* The 252 daily simple returns end at the decision date, so 253 closes are
  needed. With fewer rows the rebalance is skipped (return None, keep the
  current positions), as the extraction notes ask.
* Standard deviation is the sample standard deviation (ddof=1, pandas default).
  The ratio is not annualised; annualising would not change the ranking.
* Ties are broken by ticker order (alphabetical, the universe order): the
  ranking sorts by Sharpe descending, then ticker ascending; the first three
  are long and the last three short.
* If any Sharpe ratio is not finite (e.g. zero volatility), the rebalance is
  skipped (return None), the simplest reading for an undefined ranking.
* The engine's forced first decision is not a month-end; the rule is applied
  there to the latest 252 sessions all the same.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
N_SELECT = 3
LEG_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        window = prices[self.universe].iloc[-(WINDOW + 1):]
        rets = window.pct_change().iloc[1:]
        sharpe = rets.mean() / rets.std()
        if not np.isfinite(sharpe.to_numpy(dtype=float)).all():
            return None

        ranking = pd.DataFrame({"ticker": list(sharpe.index), "sharpe": sharpe.to_numpy(dtype=float)})
        ranked = list(
            ranking.sort_values(["sharpe", "ticker"], ascending=[False, True])["ticker"]
        )
        longs = ranked[:N_SELECT]
        shorts = ranked[-N_SELECT:]

        out = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        return out
