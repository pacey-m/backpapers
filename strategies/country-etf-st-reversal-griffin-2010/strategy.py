"""Short-term reversal across country ETFs (long-short).

Paper: Griffin, J. M., Kelly, P. J. and Nardari, F. (2010), "Do Market
Efficiency Measures Yield Correct Inferences? A Comparison of Developed and
Emerging Markets", Review of Financial Studies 23(8), 3225-3277.
doi:10.1093/rfs/hhq044

Rules (meta.json "rules"):
1. Universe: the 25 country ETFs listed in instruments.
2. At each weekly rebalance (last session of the week), compute each ETF's
   5-session total return from adjusted closes.
3. Rank ETFs by that return. Go long the bottom 5 (losers) at weight +1/5 each,
   and short the top 5 (winners) at weight -1/5 each. Gross exposure is 2, net
   exposure is 0.
4. Hold until the next weekly rebalance, then recompute. Ignore ETFs with
   missing data on the decision date.

Implementation notes
* The 5-session total return is close(t) / close(t-5) - 1 on adjusted closes
  (dividends included through the adjustment).
* ETFs whose return is NaN (missing or non-positive price) are dropped from the
  ranking. If fewer than 10 ETFs remain, the long and short legs could not be
  five distinct ETFs each, so the strategy holds nothing (this matches the
  extraction notes). The engine's data-coverage rules make this case rare.
* Ties in the return are broken deterministically by ticker (alphabetical).
* The engine's forced first decision is not a week-end; the same rule is
  applied there with the latest close.
* Orders execute at the next session's close (engine EXEC_LAG).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 5      # sessions in the return window
N_LEG = 5          # ETFs per leg
LEG_WEIGHT = 1.0 / N_LEG


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWQ", "EWI", "EWP", "EWL", "EWC", "EWA",
        "EWH", "EWS", "EWT", "EWY", "EWZ", "EWW", "EWM", "EZA", "THD",
        "TUR", "INDA", "EPOL", "EWD", "EWK", "EWN", "EIDO",
    ]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        last = prices.iloc[-1]
        base = prices.iloc[-1 - FORMATION]
        valid = (last > 0) & (base > 0)
        ret = (last / base.where(valid) - 1.0).where(valid)
        ret = ret.replace([np.inf, -np.inf], np.nan).dropna()
        if len(ret) < 2 * N_LEG:
            return {}

        ranked = pd.DataFrame({"ret": ret.to_numpy(), "ticker": ret.index.astype(str)})
        ranked = ranked.sort_values(["ret", "ticker"], kind="mergesort")
        losers = list(ranked["ticker"].iloc[:N_LEG])
        winners = list(ranked["ticker"].iloc[-N_LEG:])

        out: dict[str, float] = {}
        for t in losers:
            out[t] = float(LEG_WEIGHT)
        for t in winners:
            out[t] = float(-LEG_WEIGHT)
        return out
