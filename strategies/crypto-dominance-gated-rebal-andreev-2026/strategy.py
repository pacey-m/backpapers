"""Crypto basket rebalancing gated by dominance momentum.

Paper: Andreev, M. A. and Howden, J. (2026), "Non-Extractability of the
Rebalancing Premium", SSRN working paper 7718659. doi:10.2139/ssrn.7718659

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, XRP-USD, LTC-USD, ADA-USD on the 24/7 crypto
   calendar (daily closes at 24:00 UTC). Target weights are equal: 20% of NAV
   each, fully invested, long only, no leverage.
2. Decision dates: the last session of each week (weekly rebalance W).
3. Dominance signal: on decision date t, set the anchor date a = t - 90
   calendar days (sessions).
4. For any date s at or after a, compute hypothetical buy-and-hold weights from
   equal weights at the anchor: v_i(s) = P_i(s) / P_i(a), and
   w_i(s) = v_i(s) / sum_j v_j(s).
5. Concentration is the Herfindahl index H(s) = sum_i w_i(s)^2.
6. Compute H(t) and H(t-30), the latter using the same anchor a. Dominance is
   rising if H(t) > H(t-30).
7. If dominance is NOT rising (H(t) <= H(t-30)), return target weights of 20%
   in each of the five coins, which rebalances the basket back to equal weights.
8. If dominance IS rising, return 'no change': keep current holdings and let
   their weights drift with prices.
9. On the first decision date with enough history, always return the equal 20%
   weights to open the basket.
10. There is never any cash or short position, apart from residuals from drift;
    the sum of weights is 1.

Implementation notes
* Every UTC day is a session, so t - 90 and t - 30 are taken by position in the
  price index: t is row -1, t - 30 is row -31 and the anchor a is row -91.
  lookback = 120 days (the 120-day warm-up named in meta) covers the 91 rows needed.
* Rule 9 is read as: when the strategy holds nothing (ctx.holdings is empty),
  it opens the basket at equal weights regardless of the gate. This also covers
  the engine's forced first decision, which is not a Sunday.
* "No change" is returned as None, so nothing is traded and the holdings drift.
* Prices are forward-filled defensively. If the signal still cannot be computed
  (too few rows, or a missing or non-positive price), the strategy keeps its
  current holdings, or opens the basket when it holds nothing and the history
  is long enough.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "ADA-USD"]
ANCHOR_DAYS = 90
CHANGE_DAYS = 30
TARGET = 0.20


def _herfindahl(rel: pd.Series) -> float:
    """Herfindahl index of the weights implied by relative values v_i."""
    w = rel / rel.sum()
    return float((w ** 2).sum())


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "W"
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        equal = {t: TARGET for t in self.universe}
        if len(prices) < ANCHOR_DAYS + 1:
            return None

        # Rule 9: open the basket on the first decision with enough history.
        if not ctx.holdings:
            return equal

        px = prices[self.universe].ffill()
        p_a = px.iloc[-(ANCHOR_DAYS + 1)]
        p_t = px.iloc[-1]
        p_m = px.iloc[-(CHANGE_DAYS + 1)]
        vals = np.concatenate([p_a.to_numpy(), p_t.to_numpy(), p_m.to_numpy()])
        if not np.all(np.isfinite(vals)) or np.any(vals <= 0.0):
            return None

        h_t = _herfindahl(p_t / p_a)
        h_m = _herfindahl(p_m / p_a)

        if h_t > h_m:
            return None  # dominance rising: let the weights drift
        return equal  # dominance flat or falling: rebalance to equal weights
