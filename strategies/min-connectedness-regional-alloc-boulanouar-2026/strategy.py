"""Minimum-connectedness regional equity allocation (correlation proxy).

Paper: Boulanouar, Z., Ghorbel, A., Ghallabi, F. and Farid, S. (2026), "Shock
transmission and portfolio trade-offs in ESG-Shariah and Islamic equity
markets", Finance Research Letters. doi:10.1016/j.frl.2026.111150

Rules (meta.json "rules"):
1. Each week, on the last session of the week, compute weekly returns from the
   last session's close of each week for the 8 ETFs, using the most recent
   104 weeks.
2. Compute the correlation matrix of these weekly returns. For each ETF, its
   connectedness score is its average correlation with the other 7 ETFs,
   floored at 0.05.
3. Set the raw weight of each ETF to 1 / score. Normalise the weights to sum
   to 1.
4. Cap each weight at 30%. Redistribute any excess pro rata among the uncapped
   ETFs and repeat until no weight exceeds the cap.
5. Hold the resulting long-only weights with no leverage and no cash. Do not
   trade until 104 weeks of history are available.
6. Because the strategy is always fully invested in equities, it will be
   mostly correlated with the equity market.

Implementation notes
* Week-end closes are the last close of each calendar week (Monday-Sunday) in
  the window. The decision date's close is the last row, so it closes the
  current week (on the engine's forced first decision, which is not a
  week-end, the latest close stands in for it). 105 week-end closes give the
  104 weekly returns.
* lookback = 600 sessions (about 120 weeks) always holds 105 week-end closes.
  If fewer than 104 weekly returns exist, the decision returns None (no trade).
* An ETF with a zero-variance return series (undefined correlation) is dropped
  for that date; scores of the others are then averaged over the remaining
  ETFs. If too few ETFs remain for the 30% cap to be feasible, the weights stop
  at the cap and the remainder sits in cash (never happens with 8 ETFs).
* "Redistribute pro rata" is read as in proportion to the uncapped ETFs'
  current weights.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WEEKS = 104
SCORE_FLOOR = 0.05
CAP = 0.30


def _cap_weights(w: pd.Series, cap: float) -> pd.Series:
    w = w.copy()
    capped: set[str] = set()
    for _ in range(len(w) + 1):
        over = [t for t in w.index if t not in capped and w[t] > cap + 1e-12]
        if not over:
            break
        excess = float(sum(w[t] - cap for t in over))
        for t in over:
            w[t] = cap
            capped.add(t)
        free = [t for t in w.index if t not in capped]
        free_sum = float(w[free].sum()) if free else 0.0
        if not free or free_sum <= 0.0:
            break
        for t in free:
            w[t] = w[t] + excess * w[t] / free_sum
    return w


class Strategy(BaseStrategy):
    universe = ["SPY", "EZU", "EWJ", "EWU", "EEM", "EWC", "EWA", "INDA"]
    rebalance = "W"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        week_end = prices.groupby(prices.index.to_period("W")).last()
        rets = week_end.pct_change().iloc[1:]
        if len(rets) < WEEKS:
            return None
        rets = rets.iloc[-WEEKS:]

        std = rets.std()
        valid = [t for t in self.universe
                 if np.isfinite(std[t]) and std[t] > 0.0 and rets[t].notna().all()]
        if len(valid) < 2:
            return None

        corr = rets[valid].corr().to_numpy()
        n = len(valid)
        avg = (corr.sum(axis=1) - np.diag(corr)) / (n - 1)
        score = pd.Series(np.maximum(avg, SCORE_FLOOR), index=valid)

        raw = 1.0 / score
        w = _cap_weights(raw / raw.sum(), CAP)
        return {t: (float(w[t]) if t in w.index else 0.0) for t in self.universe}
