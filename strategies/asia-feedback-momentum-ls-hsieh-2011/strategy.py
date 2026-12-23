"""Positive-feedback momentum across emerging Asian country ETFs.

Paper: Hsieh, M.-F., Yang, T.-Y., Yang, Y.-T. and Lee, J.-S. (2011), "Evidence
of herding and positive feedback trading for mutual funds in emerging Asian
countries", Quantitative Finance. doi:10.1080/14697688.2010.506882

Rules (meta.json "rules"):
1. At each month-end, compute each ETF's total return over the last 63 sessions
   from adjusted closes.
2. Rank the 10 ETFs by that return.
3. Go long the top 3 at 30% of NAV each and short the bottom 3 at 30% of NAV
   each. The 4 middle ETFs get weight 0.
4. Gross exposure is 1.8 and net exposure is 0. Rebalance monthly and hold
   until the next month-end.

Implementation notes
* The 63-session return is close[t] / close[t-63] - 1, which needs 64 rows;
  lookback = 70 leaves a margin.
* An ETF without a valid price 63 sessions back (fewer than 63 sessions of
  history) or at t is skipped, as the extraction notes ask. If fewer than 6 ETFs
  qualify, the top 3 and bottom 3 cannot both be filled without overlap, so the
  portfolio holds nothing that month. That is our simplest reading of the rules.
* Ties in the return are broken by ticker (alphabetical), so the result is
  deterministic.
* The engine's forced first decision is not a month-end; the latest close
  stands in for the month-end close there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 63
N_LONG = 3
N_SHORT = 3
LEG_WEIGHT = 0.30


class Strategy(BaseStrategy):
    universe = ["EWY", "EWT", "EWH", "EWS", "EWM", "THD", "EIDO", "EPHE", "INDA", "FXI"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return out

        last = prices.iloc[-1]
        past = prices.iloc[-(LOOKBACK_SESSIONS + 1)]
        scored: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            p1, p0 = float(last[t]), float(past[t])
            if math.isnan(p1) or math.isnan(p0) or p0 <= 0.0:
                continue
            scored.append((p1 / p0 - 1.0, t))

        if len(scored) < N_LONG + N_SHORT:
            return out

        ranked = sorted(scored, key=lambda x: (-x[0], x[1]))
        for _, t in ranked[:N_LONG]:
            out[t] = LEG_WEIGHT
        for _, t in ranked[-N_SHORT:]:
            out[t] = -LEG_WEIGHT
        return out
