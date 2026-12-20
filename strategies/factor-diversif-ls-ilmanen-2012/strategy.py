"""Cross-asset long-short momentum and carry factor diversification.

Paper: Ilmanen, A. S. and Kizer, J. (2012), "The Death of Diversification Has
Been Greatly Exaggerated", Journal of Portfolio Management 38(3), 15-27.
doi:10.3905/jpm.2012.38.3.015

Rules (meta.json "rules"):
1. Groups: equity (ES, NQ, YM, RTY), bonds (ZT, ZF, ZN, ZB), commodities
   (CL, NG, GC, HG, ZC, ZS, ZW), currencies (6E, 6J, 6B, 6A, 6C).
2. At each month-end, for each instrument compute the momentum signal (return
   over the last 252 sessions, from the back-adjusted price series) and the
   carry signal (annualised roll yield on that date, positive = backwardation).
3. For each factor and each group, rank the instruments by the signal. Go long
   the top floor(n/2) and short the bottom floor(n/2); if n is odd, the middle
   one gets zero. Within a group, longs share +1 equally and shorts share -1
   equally, so the group is dollar-neutral with gross 2 before scaling.
4. Each group gets 1/4 of a factor sleeve. Each factor sleeve has gross exposure
   0.75, so an instrument weight is 0.75 * group_weight / 4 (the group's
   per-instrument weight is +/- 1/(2*floor(n/2))), multiplied by 1/2 for the
   signed gross-2 convention. In effect each factor sleeve has gross 0.75 and
   total gross is at most 1.5.
5. Final weight = momentum sleeve weight + carry sleeve weight (50/50 factor
   mix, built into the sleeve scaling above). Skip any instrument with missing
   data. Hold to the next month-end.

Implementation notes
* Per-instrument sleeve weight = (+/-1/k) * 0.75 / 4 * 1/2 with k = floor(n/2):
  a group has gross 2 * 0.75/8 = 0.1875, four groups give a sleeve gross of 0.75.
* Momentum = close[t] / close[t-252] - 1 (253 rows needed; lookback 300).
  Carry = ctx.carry[ticker]. An instrument with a missing or non-finite signal
  is dropped from that factor's ranking in its group (n shrinks); a group with
  fewer than 2 usable instruments gets no position in that sleeve, and its 1/4
  share stays in cash (no re-scaling of other groups).
* Ties are broken deterministically by ticker name.
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = {
    "equity": ["ES=F", "NQ=F", "YM=F", "RTY=F"],
    "bonds": ["ZT=F", "ZF=F", "ZN=F", "ZB=F"],
    "commodities": ["CL=F", "NG=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "ZW=F"],
    "currencies": ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F"],
}
MOM_SESSIONS = 252
SLEEVE_GROSS = 0.75
N_GROUPS = 4


def _sleeve(signals: dict[str, float]) -> dict[str, float]:
    """Long-short weights within each group for one factor's signals."""
    out: dict[str, float] = {}
    scale = SLEEVE_GROSS / N_GROUPS * 0.5
    for members in GROUPS.values():
        valid = [(signals[t], t) for t in members if t in signals]
        n = len(valid)
        if n < 2:
            continue
        k = n // 2
        ranked = sorted(valid, key=lambda x: (-x[0], x[1]))
        for _, t in ranked[:k]:
            out[t] = out.get(t, 0.0) + scale / k
        for _, t in ranked[n - k:]:
            out[t] = out.get(t, 0.0) - scale / k
    return out


class Strategy(BaseStrategy):
    universe = [t for members in GROUPS.values() for t in members]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        mom: dict[str, float] = {}
        carry: dict[str, float] = {}
        for t in self.universe:
            if t in prices.columns and len(prices) > MOM_SESSIONS:
                now = float(prices[t].iloc[-1])
                then = float(prices[t].iloc[-1 - MOM_SESSIONS])
                if math.isfinite(now) and math.isfinite(then) and then > 0.0 and now > 0.0:
                    mom[t] = now / then - 1.0
            c = ctx.carry.get(t)
            if c is not None and math.isfinite(float(c)):
                carry[t] = float(c)

        w_mom = _sleeve(mom)
        w_carry = _sleeve(carry)
        return {
            t: float(w_mom.get(t, 0.0) + w_carry.get(t, 0.0)) for t in self.universe
        }
