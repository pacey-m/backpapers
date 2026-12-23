"""Credit market signal leading AUD/JPY carry currencies.

Paper: Zhang, G., Yau, J. and Fung, H.-G. (2010), "Do credit default swaps
predict currency values?", Applied Financial Economics.
doi:10.1080/09603100903459774

Rules (meta.json "rules"):
1. Each session, compute the credit proxy r = ratio(t) / ratio(t-5) - 1, where
   ratio = HYG adjusted close / IEF adjusted close.
2. If r > 0 (credit risk falling), set weights FXA = +0.5 and FXY = -0.5.
3. If r < 0, set weights FXA = -0.5 and FXY = +0.5.
4. HYG and IEF always have weight 0, and any remaining capital stays in cash.
5. Rebalance daily. The signal is always on, so the strategy is never flat; the
   exposure is market-neutral between AUD and JPY.

Implementation notes
* ratio(t-5) is the ratio five rows before the decision date's row, so the
  window needs 6 rows. With fewer than 6 rows, or a non-finite ratio change
  (e.g. a zero price), all weights are 0.
* If r is exactly 0, nothing changes: the method returns None and keeps the
  previous positions (from the extraction notes).
* "Rebalance daily" is read literally: on every other session the target
  weights are sent again, so drift is reset to +/-0.5 each day.
* Orders execute at the next session's close (handled by the engine).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LAG = 5
WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["HYG", "IEF", "FXA", "FXY"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        flat = {"HYG": 0.0, "IEF": 0.0, "FXA": 0.0, "FXY": 0.0}
        if len(prices) < LAG + 1:
            return flat

        hyg_now, ief_now = float(prices["HYG"].iloc[-1]), float(prices["IEF"].iloc[-1])
        hyg_then = float(prices["HYG"].iloc[-1 - LAG])
        ief_then = float(prices["IEF"].iloc[-1 - LAG])
        if ief_now == 0.0 or ief_then == 0.0:
            return flat
        ratio_now = hyg_now / ief_now
        ratio_then = hyg_then / ief_then
        if ratio_then == 0.0:
            return flat
        r = ratio_now / ratio_then - 1.0
        if not math.isfinite(r):
            return flat

        if r > 0.0:
            return {"HYG": 0.0, "IEF": 0.0, "FXA": WEIGHT, "FXY": -WEIGHT}
        if r < 0.0:
            return {"HYG": 0.0, "IEF": 0.0, "FXA": -WEIGHT, "FXY": WEIGHT}
        return None
