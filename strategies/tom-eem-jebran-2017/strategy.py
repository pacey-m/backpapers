"""Turn-of-month in emerging market equities (EEM).

Paper: Jebran, K. and Chen, S. (2017), "Examining anomalies in Islamic equity
market of Pakistan", Journal of Sustainable Finance & Investment.
doi:10.1080/20430795.2017.1289455

Rules (meta.json "rules"):
1. Universe: EEM only. Rebalance daily, using NYSE sessions.
2. For each session, label it by its position in its calendar month: the first,
   second and third sessions of the month are positions 1, 2 and 3; the last
   session of the month is the final one.
3. Target weight on a session is +1.0 (100% of NAV in EEM) if that session is
   the last session of a month, or is among the first 3 sessions of a month.
   Otherwise the target weight is 0 (cash, no interest).
4. The position is therefore entered at the close of the second-to-last
   session's decision, as the engine executes at the next session's close. The
   coder must set the weights so that EEM is held across the returns of the
   last session's close to the third session's close of the next month: in
   total the position is long from the last session's close through the third
   session's close.
5. No shorting, no leverage. Expected time in the market is about 4 of 21
   sessions (about 19%), so the strategy is out of the market about 80% of the
   time.

Implementation notes
* Month positions come from the engine's NYSE calendar (ctx.session_of_month and
  ctx.sessions_left_in_month). The NYSE schedule is published in advance, so
  knowing that tomorrow is the month's last session is not look-ahead.
* A decision at t executes at the close of t + 1. To be long from the last
  session's close (L) through the close of session 3 of the next month:
    - decision at L-1 (sessions_left_in_month == 1): weight 1.0 (buy at L close);
    - decision at L (sessions_left_in_month == 0): weight 1.0 (keep);
    - decision at session 1: weight 1.0 (keep);
    - decision at session 2: weight 0.0 (sell at session 3 close);
    - every other decision: weight 0.0.
  The realised holding therefore earns the returns of sessions 1, 2 and 3 of
  the new month (close of L to close of session 3).
* With 100% in a single asset there is no drift, so re-sending 1.0 while held
  does not trade.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        hold = ctx.sessions_left_in_month <= 1 or ctx.session_of_month == 1
        return {TICKER: WEIGHT if hold else 0.0}
