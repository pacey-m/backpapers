"""Overnight gap reversal in US sector ETFs (long-short, 126 days).

Paper: Zhao, S. (2026), "The Overnight Gap Reversal Anomaly in US Equity Sectors:
Microstructure Evidence, Multi-Factor Alpha, and Portable Alpha Integration with
Multi-Asset Risk Parity (2000–2026)", Zenodo (working paper).
doi:10.5281/zenodo.25434509

Rules (meta.json "rules"):
1. Universe: the nine sector ETFs XLK, XLF, XLE, XLV, XLI, XLY, XLP, XLU and XLB.
2. For each ETF and session k, split the split- and dividend-adjusted
   close-to-close return into an intraday part, r_itd(k) = close(k) / open(k) - 1
   (unadjusted prices of the same day), and an overnight part,
   r_ovn(k) = (1 + r_tot(k)) / (1 + r_itd(k)) - 1, where r_tot(k) is the adjusted
   close of k over the adjusted close of k-1, minus 1.
3. The signal date is the last session of each calendar month. For each ETF,
   compound the 126 daily overnight returns ending on and including that session:
   C = product of (1 + r_ovn) - 1. The score is S = -C.
4. Rank the ETFs by S from highest to lowest (lowest trailing overnight return
   first). Give +1/3 of NAV to each of the top three, -1/3 to each of the bottom
   three (the highest overnight returns) and 0 to the middle three, for 100% long
   and 100% short. Break exact ties by the order of the universe list (our choice).
5. Trade with a one-session lag: on the first session of the following month,
   decide at close-1 using only the signal computed through the previous
   month-end, so that the orders fill at that session's close. On all other
   sessions return no change and hold the positions until the next monthly trade.

Implementation notes
* One daily bar per session with a decision at "close-1". The current day's bar
  is still in progress then, so on the first session of a month the last row of
  ``prices`` is the previous month-end.
* The engine's bars are split- and dividend-adjusted. r_itd is a ratio of two
  prices from the same day, so the adjustment cancels and it equals the
  unadjusted intraday return.
* 126 overnight returns need 127 daily bars. If any ETF lacks them, nothing is
  traded.
* The engine's forced initial decision is not the first session of a month, so
  it returns no change; the portfolio stays in cash until the first monthly trade.
* Positions drift between monthly trades and are not reset.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB"]
SIGNAL_SESSIONS = 126
LEG_SIZE = 3
LEG_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Day"
    fields = ["open", "close"]
    lookback = SIGNAL_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.session_of_month != 1 or len(prices) < SIGNAL_SESSIONS + 1:
            return None

        opens = prices["open"][SECTORS].iloc[-(SIGNAL_SESSIONS + 1):]
        closes = prices["close"][SECTORS].iloc[-(SIGNAL_SESSIONS + 1):]

        total = closes / closes.shift(1) - 1.0
        intraday = closes / opens - 1.0
        overnight = ((1.0 + total) / (1.0 + intraday) - 1.0).iloc[1:]
        if not np.isfinite(overnight.to_numpy()).all():
            return None

        compounded = (1.0 + overnight).prod() - 1.0
        score = -compounded
        # sorted() is stable, so exact ties keep the universe order.
        ranked = sorted(SECTORS, key=lambda ticker: -float(score[ticker]))

        target = {ticker: 0.0 for ticker in SECTORS}
        for ticker in ranked[:LEG_SIZE]:
            target[ticker] = LEG_WEIGHT
        for ticker in ranked[-LEG_SIZE:]:
            target[ticker] = -LEG_WEIGHT
        return target
