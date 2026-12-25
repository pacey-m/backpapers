"""US-lead spillover into Asia-Pacific country ETFs.

Paper: Fatima, A., Rashid, A. and Khan, A. (2018), "Asymmetric impact of shocks
on Islamic stock indices: a cross country analysis", Journal of Islamic
Marketing. doi:10.1108/jima-04-2017-0043

Rules (meta.json "rules"):
1. Universe: signal instrument SPY (never traded, weight 0) and a traded basket
   of EWJ, EWH, EWS, EWY, EWT, EWA.
2. Each session close t, compute SPY's one-day close-to-close return
   r = close_t / close_{t-1} - 1.
3. If r > +0.5%: target weight +1/6 in each basket ETF (total long 100% of NAV).
4. If r < -0.5%: target weight -1/6 in each basket ETF (total short 100% of NAV).
5. Otherwise: all weights 0 (flat, cash earns nothing). The position is
   recomputed every day, so it is held for one session only; there is no
   'no change' carry-over.
6. Orders fill at the next session's close, as in the engine. The position is
   expected to be flat roughly 60-70% of sessions in typical volatility regimes.

Implementation notes
* Full target weights are returned every session (never None), so a position
  held on consecutive signal days is rebalanced back to exactly 1/6 per ETF.
* SPY always gets weight 0.0.
* If fewer than two SPY closes are available, or the return is not finite,
  the portfolio is flat.
* Thresholds are strict: r exactly +/-0.5% means flat.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
BASKET = ["EWJ", "EWH", "EWS", "EWY", "EWT", "EWA"]
THRESHOLD = 0.005
LEG = 1.0 / len(BASKET)


class Strategy(BaseStrategy):
    universe = ["SPY", "EWJ", "EWH", "EWS", "EWY", "EWT", "EWA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        w = 0.0
        spy = prices[SIGNAL].dropna()
        if len(spy) >= 2:
            prev, last = float(spy.iloc[-2]), float(spy.iloc[-1])
            if prev > 0.0 and math.isfinite(prev) and math.isfinite(last):
                r = last / prev - 1.0
                if r > THRESHOLD:
                    w = LEG
                elif r < -THRESHOLD:
                    w = -LEG
        out = {SIGNAL: 0.0}
        out.update({t: float(w) for t in BASKET})
        return out
