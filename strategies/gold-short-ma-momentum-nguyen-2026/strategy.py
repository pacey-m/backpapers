"""Short-window mean-return momentum on gold.

Paper: Nguyen, T. B., Nguyen, V. T. and Nguyen, A. T. (2026), "Do short-term
momentum profits survive realised bid-ask spreads? Evidence from the Vietnamese
physical gold market", Journal of Economic and Banking Studies 6(3), 17-26.
doi:10.59276/2734-9853/jebs.bav.1563

Rules (meta.json "rules"):
1. Decide on every session using GLD's adjusted closes.
2. Compute the simple average of GLD's daily returns over the last 5 sessions,
   ending at the current close.
3. If the average is greater than 0, the target weight in GLD is +1.0;
   otherwise the target weight is 0 and the capital stays in cash (no interest).
4. There is no shorting and no leverage. The rule is expected to be out of the
   market roughly 40-50% of the time.
5. Orders fill at the next session's close, as the engine does by default.

Implementation notes
* Daily returns are simple close-to-close returns. Five returns need six closes,
  the last of which is the decision date's close.
* If fewer than six valid closes are available, or the average is NaN, there is
  no signal and the target weight is 0.
* The target weight is returned every session. A 100% GLD position does not
  drift away from a weight of 1.0, so re-sending 1.0 while already long trades
  essentially nothing.
* lookback = 10 sessions is more than the six closes the signal needs.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 5
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["GLD"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices["GLD"].dropna()
        if len(closes) < WINDOW + 1:
            return {"GLD": 0.0}
        daily = closes.pct_change().iloc[-WINDOW:]
        mean_ret = float(daily.mean())
        if mean_ret != mean_ret:  # NaN: no signal
            return {"GLD": 0.0}
        return {"GLD": LONG_WEIGHT if mean_ret > 0.0 else 0.0}
