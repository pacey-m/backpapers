"""Turn-of-the-month effect in Indian equities (BSE Sensex, proxied by INDA).

Paper: Chandra, A. (2011), "Stock Market Anomalies: A Test of Calendar Effect
in the Bombay Stock Exchange (BSE)", Indian Journal of Finance.

Rules (meta.json "rules"):
1. Use daily adjusted closes of INDA on NYSE sessions. Rebalance daily.
2. The turn-of-month window is the last session of a calendar month plus the
   first three sessions of the next month. The position is held from the close
   of the last session of the month to the close of the third session of the
   new month, so it earns the returns of sessions 1, 2 and 3 of the new month.
3. Because trades fill at the next session's close, set the target weight on
   decision date t as follows: weight +1.0 if t is the second-to-last session
   of a month, the last session of a month, or the first session of a month;
   weight 0 on every other date. The position is therefore entered at the last
   session's close and exited at the third session's close.
4. Never short. Cash earns nothing. The strategy is expected to be out of the
   market roughly 80% of sessions.
5. Session positions within a month are counted from the sessions present in
   the INDA price index, by calendar month.

Implementation notes
* The session's position in its month comes from ctx: sessions_left_in_month
  (0 = last session, 1 = second-to-last) and session_of_month (1 = first).
  These follow the published NYSE schedule, which is the calendar of the INDA
  price index, so they match rule 5 exactly (holidays included) without
  looking ahead in the price data; the extraction notes' weekday
  approximation is not needed.
* While the target is +1.0 and INDA is already held, the position is kept
  as it is (None) rather than rebalanced back to exactly 1.0 every day; the
  target is unchanged, only drift is not traded. Likewise nothing is traded
  when the target is 0 and nothing is held.
* Weight is 0 until INDA has a valid latest close and at least MIN_ROWS rows.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
WEIGHT = 1.0
MIN_ROWS = 2


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = ctx.holdings.get(TICKER, 0.0) != 0.0

        series = prices[TICKER] if TICKER in prices.columns else pd.Series(dtype=float)
        last = float(series.iloc[-1]) if len(series) > 0 else float("nan")
        has_data = len(series.dropna()) >= MIN_ROWS and math.isfinite(last)

        in_window = (
            ctx.sessions_left_in_month in (0, 1) or ctx.session_of_month == 1
        )
        target = WEIGHT if (in_window and has_data) else 0.0

        if target > 0.0 and held:
            return None
        if target == 0.0 and not held:
            return None
        return {TICKER: float(target)}
