"""Month-End Stock-Bond Rebalancing Fade (SPY/TLT).

Paper: Varna, R. (2026), "The Sharpe That Forgot the Cash: Claimed versus
Replicated Performance across 252 Systematic Strategies", Zenodo.
doi:10.5281/zenodo.25781296

Rules (meta.json "rules"):
1. Trade only SPY and TLT, as one long-short pair around the end of each
   calendar month.
2. On each daily close, count the NYSE sessions that remain in the current month
   after the decision date, using the exchange's holiday calendar (our choice).
3. When exactly 6 sessions remain, compute each ETF's month-to-date return: the
   decision date's adjusted close divided by the adjusted close of the previous
   month's last session, minus 1 (our choice of signal measure).
4. On that day, if SPY's month-to-date return is higher than TLT's, target -50%
   SPY and +50% TLT. If it is lower, target +50% SPY and -50% TLT. If they are
   equal, stay flat. The position is filled at the next close, when 5 sessions
   remain, and so earns the returns of the last five sessions of the month.
5. When exactly 1 session remains in the month, set both weights to zero, so the
   position is closed at the month's last close.
6. On all other days make no change. The strategy is flat, with uninvested cash
   earning nothing, for roughly three quarters of the time.

Implementation notes
* The session count is ctx.sessions_left_in_month, which the engine takes from
  the published NYSE schedule (holidays included), so no holiday calendar is
  rebuilt here.
* The previous month-end close is the last row of ``prices`` dated in an earlier
  month. lookback = 30 sessions always reaches it when 6 sessions remain.
* If either month-to-date return cannot be computed (a missing price), the
  strategy stays flat.
* "No change" returns None, so the legs drift with prices between entry and exit.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_SESSIONS_LEFT = 6
EXIT_SESSIONS_LEFT = 1
LEG = 0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        flat = {"SPY": 0.0, "TLT": 0.0}

        if ctx.sessions_left_in_month == EXIT_SESSIONS_LEFT:
            return flat
        if ctx.sessions_left_in_month != ENTRY_SESSIONS_LEFT:
            return None

        months = prices.index.to_period("M")
        earlier = prices.loc[months < months[-1]]
        if earlier.empty:
            return flat

        mtd = prices.iloc[-1] / earlier.iloc[-1] - 1.0
        spy = float(mtd["SPY"])
        tlt = float(mtd["TLT"])
        if not (math.isfinite(spy) and math.isfinite(tlt)):
            return flat

        if spy > tlt:
            return {"SPY": -LEG, "TLT": LEG}
        if spy < tlt:
            return {"SPY": LEG, "TLT": -LEG}
        return flat
