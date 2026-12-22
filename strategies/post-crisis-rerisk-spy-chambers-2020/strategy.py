"""Post-crisis equity re-risking (endowment countercyclical behaviour).

Paper: Chambers, D., Dimson, E. and Kaffe, C. (2020), "Seventy-Five Years of
Investing for Future Generations", Financial Analysts Journal.
doi:10.1080/0015198x.2020.1802984

Rules (meta.json "rules"):
1. Decide each session using SPY adjusted closes.
2. Crisis trigger: the SPY close is at least 20% below its maximum close over
   the previous 500 sessions (use all available history up to 500 sessions).
3. On a trigger day, set the position to long SPY at weight 1.0 and record the
   trigger date. Orders fill at the next session's close.
4. While invested, any new trigger day resets the trigger date.
5. Exit to cash (weight 0) when 252 sessions have passed since the latest
   trigger date. Otherwise keep the position unchanged.
6. When not invested, hold 100% cash (weight 0, no interest). The strategy is
   expected to be out of the market the large majority of the time.

Implementation notes
* No state is kept between calls. The latest trigger date is recomputed from
  the price window on every decision. A session is a trigger day when its close
  is <= 0.8 x the maximum of the 500 closes before it. Fewer closes are used if
  the window is shorter, but at least 250 are required, per the extraction notes.
* lookback = 752 sessions, which fits inside the warm-up data. Only a trigger in
  the last 252 rows can still be active, and the earliest of those rows (index
  500) has exactly 500 closes before it. So every trigger that matters uses a
  full 500-session peak window.
* "Sessions passed" since the latest trigger = rows of ``prices`` after it.
  When it reaches 252 and SPY is held, the position goes to 0.
* A trigger while already invested only resets the trigger date. The held
  position is kept (returned as ``None``) rather than rebalanced back to 1.0.
* If SPY is not held but the latest trigger was fewer than 252 sessions ago,
  the strategy goes long at weight 1.0. This covers a trigger day itself, and
  the first backtest decision falling inside a trigger window.
* On all other days nothing changes (``None``).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
PEAK_WINDOW = 500
MIN_HISTORY = 250
DRAWDOWN = 0.20
HOLD_SESSIONS = 252
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = PEAK_WINDOW + HOLD_SESSIONS  # 752

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        close = prices[TICKER]
        peak = close.shift(1).rolling(PEAK_WINDOW, min_periods=MIN_HISTORY).max()
        trigger = (close <= (1.0 - DRAWDOWN) * peak).to_numpy(dtype=bool)
        trigger_idx = np.flatnonzero(trigger)

        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if len(trigger_idx) == 0:
            return {TICKER: 0.0} if held else None

        since = len(close) - 1 - int(trigger_idx[-1])
        in_window = since < HOLD_SESSIONS

        if held:
            return None if in_window else {TICKER: 0.0}
        return {TICKER: WEIGHT} if in_window else None
