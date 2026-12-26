"""VIX-triggered tactical asset allocation overlay.

Paper: Cloutier, R., Djatej, A. M. and Kiefer, D. (2017), "A tactical asset
allocation strategy that exploits variations in VIX", Investment Management and
Financial Innovations 14(1). doi:10.21511/imfi.14(1).2017.03

Rules (meta.json "rules"):
1. Instruments: the risk group is SPY, IWM, EFA, EEM, VNQ and DBC; the defensive
   group is IEF and TLT. ^VIX is a signal only and always has zero weight.
2. Only the tactical overlay (the difference between the tactical and the neutral
   portfolio) is traded, as a long-short position. The unchanged strategic
   allocation is not held.
3. Each day, take the latest available ^VIX daily close up to and including that
   day and assign a regime: 'low' if VIX < 15, 'high' if VIX > 25, otherwise
   'neutral' (values of exactly 15 or 25 are neutral).
4. Low regime: hold +1/12 of NAV in each of the six risk ETFs (+50% in total)
   and -25% in each of IEF and TLT (-50% in total).
5. High regime: hold -1/12 of NAV in each of the six risk ETFs (-50% in total)
   and +25% in each of IEF and TLT (+50% in total).
6. Neutral regime: all weights are zero (no overlay).
7. Trade only when the regime differs from the previous session's regime (or when
   the current holdings do not yet match a non-neutral regime at the start of the
   test); otherwise return 'no change'. The trade executes at the next session's
   close.
8. The overlay is expected to be inactive roughly half of the time.

Implementation notes
* The previous session's regime uses the latest ^VIX close available up to that
  session. If there is none, the regime counts as changed.
* Holdings "match" a non-neutral regime when all eight ETFs are held with the
  sign of their target. This covers the first decision. The check is applied on
  every session, as holdings cannot otherwise be told apart from the start of
  the test. Drift in position sizes does not trigger a trade.
* If there is no ^VIX close in the window, nothing is changed.
* Rule 8 is a description, not a condition, so it needs no code.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^VIX"
RISK = ["SPY", "IWM", "EFA", "EEM", "VNQ", "DBC"]
DEFENSIVE = ["IEF", "TLT"]
LOW_VIX = 15.0
HIGH_VIX = 25.0
RISK_WEIGHT = 1.0 / 12.0
DEFENSIVE_WEIGHT = 0.25
# +1 tilts toward risk assets, -1 toward Treasuries, 0 is no overlay.
TILT = {"low": 1.0, "neutral": 0.0, "high": -1.0}


def _regime(vix: float) -> str:
    if vix < LOW_VIX:
        return "low"
    if vix > HIGH_VIX:
        return "high"
    return "neutral"


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "EFA", "EEM", "VNQ", "DBC", "IEF", "TLT", "^VIX"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        vix = prices[SIGNAL].ffill()
        if pd.isna(vix.iloc[-1]):
            return None

        regime = _regime(float(vix.iloc[-1]))
        previous = None
        if len(vix) > 1 and not pd.isna(vix.iloc[-2]):
            previous = _regime(float(vix.iloc[-2]))

        tilt = TILT[regime]
        target = {t: tilt * RISK_WEIGHT for t in RISK}
        target.update({t: -tilt * DEFENSIVE_WEIGHT for t in DEFENSIVE})

        mismatch = regime != "neutral" and not all(
            ctx.holdings.get(t, 0.0) * w > 0.0 for t, w in target.items()
        )
        if regime == previous and not mismatch:
            return None

        target[SIGNAL] = 0.0
        return target
