"""Overnight drift in US index ETFs (close to open).

Paper: Badr, K. (2026), "Do Profitable Backtests Survive? Evidence from 325
Futures Strategy Variants Across Ten Markets", Zenodo (working paper).
doi:10.5281/zenodo.25633414

Rules (meta.json "rules"):
1. The strategy makes two decisions on every NYSE session, at times in US
   Eastern time: one at 09:31 and one at one minute before the close
   ("close-1"). Each order fills one minute after its decision.
2. At "close-1" (filling at the close, including on early-close days), set the
   target weight of DIA, QQQ and SPY to one third of NAV each, for a total long
   exposure of 100%.
3. At 09:31 on the next session (filling at 09:32), set the target weight of all
   three ETFs to zero.
4. No signal or filter is applied: the position is opened every session,
   including before weekends and holidays, and held until the next session's
   09:31 decision.
5. The portfolio is in cash, earning nothing, during the rest of the regular
   session. There are no short positions, leverage or stop-losses.

Implementation notes
* The paper does not disclose the entry or exit logic of its strategy; the rules
  above are the assumption recorded in meta.json.
* The two decisions are told apart by the clock time in ctx.time: 09:31 is the
  exit, and the other decision ("close-1", which is 15:59 or earlier on an
  early-close day) is the entry.
* The weights are fixed at one third each and are not renormalised if an ETF
  lacks a bar at a decision time.
* No price history is used, so lookback is the minimum of one bar.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

EXIT_HOUR = 9
EXIT_MINUTE = 31
ENTRY_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["DIA", "QQQ", "SPY"]
    rebalance = "I"
    lookback = 1
    decision_times = ["09:31", "close-1"]
    bar = "1Min"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_exit = ctx.time.hour == EXIT_HOUR and ctx.time.minute == EXIT_MINUTE
        target = 0.0 if is_exit else ENTRY_WEIGHT
        return {ticker: target for ticker in self.universe}
