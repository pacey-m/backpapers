"""Equal-weight minus value-weight S&P 500 spread.

Paper: Swade, A., Nolte, S., Shackleton, M. and Lohre, H. (2023), "Why Do
Equally Weighted Portfolios Beat Value-Weighted Ones?", The Journal of
Portfolio Management. doi:10.3905/jpm.2023.1.482

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Long leg: equal weight of +50% NAV spread over all S&P 500 members on the
   decision date that have a valid close (each stock weight = 0.5 / N).
3. Short leg: SPY at -50% NAV, as the value-weighted index proxy.
4. Gross exposure is 100% and net exposure is zero; no cash earns interest.
5. Hold until the next month-end rebalance, when the member list is refreshed
   and weights reset.
6. No signal filter: the position is always on.

Implementation notes
* The members are the columns of ``prices`` other than "SPY" (the engine
  supplies the point-in-time S&P 500 membership on each decision date). A
  member has a "valid close" when its close on the decision date (the last
  row) is a finite, positive number; the others are skipped.
* No signal needs history, so ``lookback`` is kept small.
* The engine's one forced initial decision (not a month-end) builds the same
  portfolio, so the strategy is invested when reporting starts.
* If no member had a valid close (or SPY's close were missing), the strategy
  holds nothing that month rather than run an unhedged leg; this edge case is
  not covered by the rules.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
LONG_LEG = 0.5
SHORT_LEG = -0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        hedge_close = last.get(HEDGE, np.nan)
        if not (np.isfinite(hedge_close) and hedge_close > 0):
            return {}
        members = last.drop(labels=[HEDGE], errors="ignore")
        valid = members[np.isfinite(members.to_numpy(dtype=float)) & (members > 0)]
        tickers = sorted(str(t) for t in valid.index)
        n = len(tickers)
        if n == 0:
            return {}
        w = LONG_LEG / n
        out: dict[str, float] = {t: float(w) for t in tickers}
        out[HEDGE] = float(SHORT_LEG)
        return out
