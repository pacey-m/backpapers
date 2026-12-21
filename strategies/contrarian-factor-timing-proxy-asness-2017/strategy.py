"""Contrarian factor timing via long-horizon relative reversal of style ETF spreads.

Paper: Asness, C. S., Chandra, S., Ilmanen, A. and Israel, R. (2017),
"Contrarian Factor Timing is Deceptively Difficult", The Journal of Portfolio
Management 43(5), 72-87. doi:10.3905/jpm.2017.43.5.072

Rules (meta.json "rules"):
1. Define five spreads (long leg minus short leg): IWD-IWF, IWM-SPY, MTUM-SPY,
   USMV-SPY, QUAL-SPY.
2. At each month-end, compute for each spread the relative return over the past
   600 sessions: (long leg close / close 600 sessions ago) minus (short leg
   close / close 600 sessions ago). Use adjusted daily closes.
3. Contrarian signal: if the relative return is below 0 (the spread is
   'cheap'), go long the spread, i.e. +0.15 in the long leg and -0.15 in the
   short leg. If it is above 0 (the spread is 'expensive'), go short the
   spread, i.e. -0.15 in the long leg and +0.15 in the short leg.
4. Sum the leg weights per ticker across spreads, so SPY nets out. Gross
   exposure is at most 1.5. Cash earns nothing.
5. Hold until the next month-end. Always invested in some spread, so there is
   no out-of-market period.
6. If any ETF has fewer than 601 sessions of history on a decision date, skip
   that spread (weight 0).

Implementation notes
* lookback = 601 rows: the decision date's close and the close 600 sessions
  earlier (the first row of the window).
* A spread whose legs lack a valid (non-NaN, positive) price at both ends of
  the 600-session window, or whose window is shorter than 601 rows, gets
  weight 0 (rule 6).
* A relative return of exactly 0 is neither below nor above 0, so that spread
  gets weight 0 (simplest reading of rule 3; practically never happens).
* Leg weights are summed per ticker (rule 4). With five spreads of +/-0.15 per
  leg the gross exposure is at most 1.5.
* The engine's forced first decision is not a month-end; the latest close is
  used there as the "month-end" close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 600
LEG_WEIGHT = 0.15
SPREADS = [
    ("IWD", "IWF"),
    ("IWM", "SPY"),
    ("MTUM", "SPY"),
    ("USMV", "SPY"),
    ("QUAL", "SPY"),
]


def _valid(x: float) -> bool:
    return not math.isnan(x) and not math.isinf(x) and x > 0.0


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF", "IWM", "SPY", "MTUM", "USMV", "QUAL"]
    rebalance = "M"
    lookback = HORIZON + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < HORIZON + 1:
            return out
        now = prices.iloc[-1]
        then = prices.iloc[-(HORIZON + 1)]
        for long_leg, short_leg in SPREADS:
            vals = [float(now[long_leg]), float(then[long_leg]),
                    float(now[short_leg]), float(then[short_leg])]
            if not all(_valid(v) for v in vals):
                continue
            rel = vals[0] / vals[1] - vals[2] / vals[3]
            if rel < 0.0:
                sign = 1.0
            elif rel > 0.0:
                sign = -1.0
            else:
                continue
            out[long_leg] += sign * LEG_WEIGHT
            out[short_leg] -= sign * LEG_WEIGHT
        return {t: float(w) for t, w in out.items()}
