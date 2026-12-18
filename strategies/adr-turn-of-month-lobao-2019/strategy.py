"""ADR turn-of-the-month basket.

Paper: Lobão, J. (2019), "Seasonal anomalies in the market for American
depository receipts", Journal of Economics, Finance and Administrative
Science. doi:10.1108/jefas-09-2018-0088

Rules (meta.json "rules"):
1. Universe: TSM, VALE, PBR, BP, equal weight, 25% each when invested.
2. Position window: long from the close of the last NYSE session of a month to
   the close of the third NYSE session of the following month. That covers
   returns of sessions 1, 2 and 3 of the new month, about 3 days per month.
   Cash otherwise.
3. Because trades fill at the next session's close, the decision on the
   penultimate session of the month sets weights to 0.25 each (entry fills at
   the last session's close).
4. Keep the 0.25 weights on every decision date up to and including the second
   session of the next month. The exit then fills at the third session's close.
5. On every other decision date set all weights to 0. The strategy is invested
   about 3 of 21 sessions, so roughly 85% of the time it is in cash. No
   leverage, no shorts.

Implementation notes
* Month boundaries come from the engine's NYSE calendar flags:
  the penultimate session is ``ctx.sessions_left_in_month == 1``, the last
  session is ``== 0``, and sessions 1 and 2 of the new month are
  ``ctx.session_of_month in (1, 2)``.
* On those four decision dates the target is 0.25 per ticker (rule 4 read
  literally: the 0.25 weights are re-sent, so small drift is rebalanced back
  to equal weight); on every other decision date all weights are 0.
* Prices are not needed for the signal; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.25
TICKERS = ["TSM", "VALE", "PBR", "BP"]


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = (
            ctx.sessions_left_in_month <= 1        # penultimate or last session
            or ctx.session_of_month in (1, 2)      # sessions 1 and 2 of new month
        )
        w = WEIGHT if in_window else 0.0
        return {t: float(w) for t in self.universe}
