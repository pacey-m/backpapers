"""Country ETF same-calendar-month seasonality (long-short).

Paper: Keloharju, M., Linnainmaa, J. T. and Nyberg, P. M. (2016), "Return
Seasonalities", The Journal of Finance 71(4), 1557-1590. doi:10.1111/jofi.12398

Rules (meta.json "rules"):
1. Universe: the 18 country ETFs listed in instruments.
2. At each month-end (decision date), take month-end adjusted closes for the
   previous 24 months plus the current one. Let P(k) be the month-end close k
   months ago, with k=0 the current month-end.
3. The target month is the month that follows the decision date. Its
   same-calendar-month return one year ago is P(11)/P(12)-1. Two years ago it
   is P(23)/P(24)-1.
4. Signal for each ETF = the average of those two returns.
5. Rank ETFs by signal. Go long the top third (rounded, at least 1 ETF) with
   equal weights summing to +0.5, and short the bottom third with equal weights
   summing to -0.5. All other ETFs get weight 0. Gross exposure is 1.0.
6. Rebalance monthly at month-end; trades execute at the next session's close.
   ETFs lacking the full 24-month history are skipped.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month in
  the window (the same session for every ETF, so a missing close shows as NaN
  rather than being replaced by an earlier day). The decision date's close is
  the last row and stands in for P(0); on the engine's forced first decision,
  which is not a month-end, the latest close plays that role.
* At least 25 month-end rows are required; otherwise no position is held.
  ETFs with a NaN or non-positive value in any needed price are dropped.
* "Top third, rounded" = round-half-up of N/3, at least 1, where N is the
  number of ETFs with a valid signal. With fewer than 2 valid ETFs nothing is
  held (long and short legs would overlap).
* Ties in the signal are broken by ticker name, so the ranking is deterministic.
* lookback = 600 sessions (about 28 months) always holds the current month
  plus 24 complete prior months.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_MONTHS = 25          # P(0) .. P(24)
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWQ", "EWA", "EWC", "EWH", "EWS", "EWY",
        "EWT", "EWZ", "EWW", "EWI", "EWP", "EWL", "EWD", "EWN", "EWM",
    ]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        dates = prices.index.to_series()
        last_sessions = dates.groupby(prices.index.to_period("M")).max()
        month_end = prices.loc[last_sessions.to_numpy()]
        if len(month_end) < N_MONTHS:
            return flat

        def p(k: int) -> pd.Series:
            return month_end.iloc[-1 - k]

        p11, p12, p23, p24 = p(11), p(12), p(23), p(24)
        signal = ((p11 / p12 - 1.0) + (p23 / p24 - 1.0)) / 2.0

        valid = [
            t for t in self.universe
            if t in signal.index
            and all(
                pd.notna(x[t]) and math.isfinite(float(x[t])) and float(x[t]) > 0.0
                for x in (p11, p12, p23, p24)
            )
            and math.isfinite(float(signal[t]))
        ]
        n_valid = len(valid)
        if n_valid < 2:
            return flat

        n_leg = max(1, int(math.floor(n_valid / 3.0 + 0.5)))
        ranked = sorted(valid, key=lambda t: (-float(signal[t]), t))
        longs = ranked[:n_leg]
        shorts = ranked[-n_leg:]

        out = dict(flat)
        for t in longs:
            out[t] = LEG_WEIGHT / n_leg
        for t in shorts:
            out[t] = -LEG_WEIGHT / n_leg
        return out
