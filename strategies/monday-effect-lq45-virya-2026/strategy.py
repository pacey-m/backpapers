"""Indonesian Monday effect: skip Mondays in an Indonesia equity ETF.

Paper: Virya, J. (2026), "Monday Effect Anomali terhadap Indeks LQ45 di Bursa
Efek Indonesia Periode 2019-2024", Jurnal Nusa Manajemen 3(3), 786-800.
doi:10.62237/jnm.v3i3.468

Rules (meta.json "rules"):
1. Trade a single instrument, EIDO, long-only, with a target weight of either
   100% or 0% of NAV.
2. Decide on every NYSE session (rebalance D). Orders fill at the next
   session's close, so a decision on day t sets the position held from the
   close of t+1 to the close of t+2.
3. If the decision date is a Thursday, set the EIDO target weight to 0. The
   sale then fills at Friday's close, so the portfolio is in cash over the
   Friday-close-to-Monday-close return, i.e. Monday's daily return.
4. On any other weekday (Monday, Tuesday, Wednesday or Friday), set the EIDO
   target weight to 100%. A Friday decision buys back at Monday's close, so the
   position is held from Tuesday's return through Thursday-close-to-Friday-close.
5. Cash earns nothing. There is no leverage and no shorting.

Implementation notes
* The weekday is taken from the decision date ``ctx.date`` (Thursday =
  day_of_week 3); prices are not needed for the signal.
* The weekday target is returned on every session. A fully invested single-ETF
  position stays at 100% of NAV as prices move, so repeating 1.0 causes no
  trade; only the Thursday exit and the Friday re-entry trade.
* Holidays follow the plain weekday rule: if Thursday is not a NYSE session,
  no exit is ordered that week; a sale filling on a different day simply
  follows the engine's next-session execution.
* lookback = 2 because no history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
THURSDAY = 3
FULL = 1.0
FLAT = 0.0


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if int(ctx.date.day_of_week) == THURSDAY:
            return {TICKER: FLAT}
        return {TICKER: FULL}
