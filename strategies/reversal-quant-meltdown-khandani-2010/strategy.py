"""Dollar-neutral weekly contrarian equity portfolio (quant meltdown factor).

Paper: Khandani, A. E. and Lo, A. W. (2010), "What happened to the quants in
August 2007? Evidence from factors and transactions data", Journal of
Financial Markets 14(1), 1-46. doi:10.1016/j.finmar.2010.07.005

Rules (meta.json "rules"):
1. Decision dates are the last NYSE session of each week. The universe is the
   S&P 500 members on that date.
2. For each stock compute the 5-session simple return from the close 5
   sessions earlier to the current close. Drop stocks with missing prices in
   that window.
3. Compute the cross-sectional mean return R_m over the remaining N stocks.
4. Raw weight for stock i is -(R_i - R_m). Stocks with the lowest returns get
   the largest long weights, and stocks with the highest returns get the
   largest short weights.
5. Scale the raw weights so that the sum of absolute weights equals 2.0. This
   gives about +1.0 long and -1.0 short, and the weights sum to about 0.
6. Cap each single-stock absolute weight at 2% before scaling. Rescale after
   the cap so that long and short books are each 1.0.
7. Hold the weights until the next weekly decision date. No cash or interest
   is assumed.

Implementation notes
* Rules 5 and 6 together are read as: each side (long, short) is normalised to
  a book of 1.0, and no name may exceed 2% in absolute weight. This is done by
  water-filling per side: names above the cap are fixed at 2% and the
  remainder of the 1.0 book is spread over the other names in proportion to
  their raw weights, repeated until no name exceeds the cap (the extraction
  step's "iterate the cap and rescale"). If a side has fewer than 50 names the
  cap cannot be met with a full 1.0 book; then every name on that side sits at
  2% and that side is smaller than 1.0.
* A stock is valid only if all 6 closes (t-5 .. t) are present and positive.
  If fewer than 50 stocks are valid, the portfolio is flat (all zeros), per
  the extraction notes.
* Stocks whose return equals the cross-sectional mean get weight 0.
* Each book is scaled by 1 - 1e-9 so floating-point rounding can never push
  gross exposure above the engine's 2.0 limit (a negligible change).
* The engine's forced first decision is not a week-end; the same rule is
  applied there to the latest 5-session window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RET_SESSIONS = 5
CAP = 0.02
BOOK = 1.0
MIN_STOCKS = 50
SAFETY = 1.0 - 1e-9


def _fill_side(raw: pd.Series) -> pd.Series:
    """Normalise positive raw weights to sum BOOK with each weight <= CAP."""
    capped = pd.Series(False, index=raw.index)
    out = pd.Series(CAP, index=raw.index, dtype=float)
    for _ in range(len(raw) + 1):
        free = ~capped
        if not free.any():
            break
        remaining = BOOK - CAP * float(capped.sum())
        free_raw = raw[free]
        scaled = free_raw / float(free_raw.sum()) * remaining
        over = scaled > CAP
        if not over.any():
            out[free] = scaled
            break
        capped[scaled[over].index] = True
    return out * SAFETY


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(RET_SESSIONS + 1):]
        if len(window) < RET_SESSIONS + 1:
            return {}
        window = window[sorted(window.columns)]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < MIN_STOCKS:
            return {}

        ret = window.iloc[-1] / window.iloc[0] - 1.0
        ret = ret[np.isfinite(ret)]
        if len(ret) < MIN_STOCKS:
            return {}

        raw = -(ret - float(ret.mean()))
        longs = raw[raw > 0]
        shorts = -raw[raw < 0]
        if longs.empty or shorts.empty:
            return {}

        w_long = _fill_side(longs)
        w_short = _fill_side(shorts)

        result: dict[str, float] = {}
        for t, w in w_long.items():
            result[str(t)] = float(w)
        for t, w in w_short.items():
            result[str(t)] = -float(w)
        return result
