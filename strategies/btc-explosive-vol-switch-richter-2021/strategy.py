"""Bitcoin explosive-volatility switch (variance-ratio proxy for GARCH change epochs).

Paper: Richter, S., Wang, W. and Wu, W. B. (2021), "Testing for parameter change
epochs in GARCH time series", Econometrics Journal. doi:10.1093/ectj/utad006

Rules (meta.json "rules"):
1. Use BTC-USD daily closes. Compute daily log returns r_t = ln(P_t / P_(t-1)).
2. On each daily decision date compute short = mean of r^2 over the last 21 days,
   and long = mean of r^2 over the last 250 days (both including today).
   Ratio = short / long.
3. State machine, initial state normal: if the state is normal and Ratio >= 2.0,
   switch to abnormal. If the state is abnormal and Ratio < 1.25, switch back to
   normal. Otherwise keep the state.
4. Target weight: +1.0 BTC-USD while the state is normal, 0 (cash) while
   abnormal. Never short.
5. Needs 251 days of history before the first decision; before that, hold 0.
   Expect to be out of the market roughly 10-20% of the time.
6. Signals are computed at the daily close (24:00 UTC); trades execute at the
   next session's close.

Implementation notes
* No state is kept between calls. The hysteresis state is rebuilt on every call
  by running the state machine, starting "normal", over every valid Ratio in the
  window (lookback = 700 days gives about 450 ratios). Because the replay starts
  at the window's first valid ratio rather than at the start of all history, the
  state could in principle differ from a full-history replay; with ~450 days of
  replay the hysteresis has almost always reset (simplest reading of the notes).
* Squared log returns are used without demeaning. A day with an undefined Ratio
  (long variance of zero) keeps the state.
* Entry/exit style: the target is sent only when it differs from what is held
  (ctx.holdings); otherwise None is returned so the position is not re-traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SHORT_WINDOW = 21
LONG_WINDOW = 250
ENTER_ABNORMAL = 2.0
EXIT_ABNORMAL = 1.25
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if len(close) < LONG_WINDOW + 1:
            return {TICKER: 0.0} if held else None

        r2 = np.log(close).diff() ** 2
        short = r2.rolling(SHORT_WINDOW).mean()
        long = r2.rolling(LONG_WINDOW).mean()
        ratio = (short / long.where(long > 0.0)).iloc[LONG_WINDOW:]

        abnormal = False
        for value in ratio.to_numpy():
            if not np.isfinite(value):
                continue
            if not abnormal and value >= ENTER_ABNORMAL:
                abnormal = True
            elif abnormal and value < EXIT_ABNORMAL:
                abnormal = False

        if abnormal:
            return {TICKER: 0.0} if held else None
        return None if held else {TICKER: LONG_WEIGHT}
