"""Contrarian on-balance volume crossover on the S&P 500.

Paper: Hsu, P.-H. and Kuan, C.-M. (2005), "Re-Examining the Profitability of
Technical Analysis with White's Reality Check", Journal of Financial
Econometrics 3(4), 606-628. https://www.econ.sinica.edu.tw/~econ/pdfPaper/04-A003.pdf

Rules (meta.json "rules"):
1. Signal data: the daily closing level and share volume of the S&P 500 index
   (^GSPC). The paper proxies the index's volume with total NYSE share volume; we
   use the volume reported for the index itself (our choice).
2. Build on-balance volume (OBV) as a running total: add the session's volume if
   the index closed above the previous close, subtract it if it closed below, and
   add nothing if the close is unchanged (the standard definition, as in the
   Sullivan-Timmermann-White rule set the authors follow).
3. At each session's close, compute the simple average of the last 5 OBV values
   and of the last 10 OBV values, both including the current session. No band,
   delay filter or fixed holding period is applied.
4. Take the opposite of the volume trend: if the 5-day average is above the
   10-day average, set SPY to -100% of NAV (short); if it is below, set SPY to
   +100% (long); if the two are exactly equal, hold no position (our choice for
   ties).
5. Decide every session and keep the position until the comparison changes. The
   index itself always has zero weight. Orders fill at the next session's close.

Implementation notes
* The starting level of the running total cancels out of the difference between
  the two averages, so OBV is accumulated from the start of the price window.
* "Keep the position": when SPY is already on the side the signal asks for (long,
  short or flat), return None, so it is not rebalanced back to 100% every day.
* A session with missing or zero index volume adds nothing to OBV. A missing
  earlier close is carried forward (no change that session). If today's index
  close is missing, nothing is changed.
* Averages that differ only by floating-point error count as a tie.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^GSPC"
TRADED = "SPY"
SHORT_WINDOW = 5
LONG_WINDOW = 10
POSITION = 1.0
TIE_TOLERANCE = 1e-9  # relative to the largest daily volume in the window


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC"]
    rebalance = "D"
    lookback = 20
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[SIGNAL]
        if len(close) < LONG_WINDOW + 1 or pd.isna(close.iloc[-1]):
            return None

        direction = np.sign(close.ffill().diff()).fillna(0.0)
        volume = ctx.bars["volume"][SIGNAL].fillna(0.0)
        obv = (direction * volume).cumsum()

        spread = float(obv.iloc[-SHORT_WINDOW:].mean() - obv.iloc[-LONG_WINDOW:].mean())
        tolerance = TIE_TOLERANCE * max(float(volume.max()), 1.0)

        if spread > tolerance:
            target = -POSITION
        elif spread < -tolerance:
            target = POSITION
        else:
            target = 0.0

        held = float(ctx.holdings.get(TRADED, 0.0))
        if np.sign(held) == np.sign(target):
            return None
        return {TRADED: target}
