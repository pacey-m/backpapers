"""Friday afternoon equity-short / gold-long divergence.

Paper: Hashimoto, K. (2026), "SMT Formal Verification of Quantitative Execution
Invariants and the Friday Afternoon Cross-Asset Exit Divergence: Microsoft Z3
Theorem Proving, Opening Range Compression Gates, and Pre-Weekend Equity vs.
Safe-Haven Gold Asymmetry", SSRN Working Paper. doi:10.2139/ssrn.7684999

Rules (meta.json "rules"):
1. Use 1-minute regular-hours bars for SPY and GLD. The strategy is called at
   two decision times each session: 11:00 ET and close-1 (15:59 ET).
2. At 11:00 ET on a Friday session: set the target weights to SPY -1.0 (short
   100% of NAV) and GLD +1.0 (long 100% of NAV). Gross exposure is 2.0. Orders
   fill one minute later (11:01).
3. If Friday is not a trading session (for example a holiday), do not trade
   that week. Do not move the trade to Thursday.
4. At close-1 (15:59 ET) on that Friday: set both weights to 0, so the
   positions are closed and fill at 16:00. No position is held over the weekend.
5. At every other decision time, on every other weekday, the target is 0 for
   both instruments: the portfolio is flat and uninvested cash earns nothing.

Implementation notes
* Friday is identified from the session date's weekday in US Eastern time
  (day_of_week == 4). Rule 3 needs no code: if Friday is a holiday there is no
  Friday session, so no 11:00 Friday decision happens.
* The close decision is "close-1", so on an early-close Friday (13:00) the exit
  is at 12:59, filling at the close; 11:00 still precedes it, so the trade runs.
* The signal uses no prices, so the 11:00 target is sent even if the 11:00 bar
  is missing; lookback is kept minimal.
* Every decision other than Friday 11:00 returns zero weights. When already
  flat this trades nothing and costs nothing.
* If ctx.time is unavailable (it should not be for intraday), the strategy
  stays flat.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FRIDAY = 4
ENTRY_HOUR = 11
ENTRY_MINUTE = 0
SPY_WEIGHT = -1.0
GLD_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD"]
    rebalance = "I"
    decision_times = ["11:00", "close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "GLD": 0.0}
        t = ctx.time
        if t is None:
            return flat
        is_friday = pd.Timestamp(ctx.date).day_of_week == FRIDAY
        is_entry_time = t.hour == ENTRY_HOUR and t.minute == ENTRY_MINUTE
        if is_friday and is_entry_time:
            return {"SPY": SPY_WEIGHT, "GLD": GLD_WEIGHT}
        return flat
