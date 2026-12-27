"""Same-half-hour continuation across currency ETFs.

Paper: Murphy, D. and Thirumalai, R. S. (2017), "Short-Term Return Predictability
and Repetitive Institutional Net Order Activity", Journal of Financial Research.
doi:10.1111/jfir.12131

Rules (meta.json "rules"):
1. Universe: FXE, FXB, FXA, FXY, FXF and FXC. Use 30-minute bars of the regular
   US session (09:30-16:00 New York time).
2. For each ETF and each session, the target half-hour return is the price at the
   end of the 10:30-11:00 bar divided by the price at the end of the 10:00-10:30
   bar of the same session, minus 1.
3. On each session, decide at 10:29 (the order fills one minute later, at about
   10:30).
4. Signal: for each ETF, the simple average of its target half-hour returns over
   the previous 20 sessions, not including the current one. A session with either
   of the two bars missing is skipped in the average. An ETF is eligible only if
   at least 15 of the 20 sessions have a valid return.
5. If fewer than 5 ETFs are eligible, take no position that day.
6. Rank the eligible ETFs by the signal. Go long the 2 highest with a weight of
   +0.25 each and short the 2 lowest with a weight of -0.25 each (gross exposure
   1.0, net zero). Break ties by the order of the universe list.
7. All other ETFs have zero weight.
8. At 10:59, set every weight to zero (the closing orders fill at about 11:00).
9. Outside this half hour the portfolio holds no positions, including overnight.

Implementation notes
* Bars are indexed by their END time, so the 10:00-10:30 bar is the row stamped
  10:30 and the 10:30-11:00 bar is the row stamped 11:00. Their closes give the
  return from exactly 10:30 to 11:00.
* The previous 20 sessions are the last 20 dates in the window before today,
  whether or not each ETF has valid bars in them. Missing bars are not filled and
  older sessions are not used to replace them. No position is taken until 20
  prior sessions exist. Early-close days are treated like any other day.
* Ties: there is one ranking from highest to lowest signal, in which an ETF
  earlier in the universe list ranks above a later one with the same signal. The
  longs are its first two names and the shorts its last two.
* Any decision other than 10:29 (the 10:59 exit) returns an empty target, which
  closes every position.
* lookback = 300 bars: 20 full sessions of 13 bars plus today's bars need at
  least 261.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_TIME = "10:29"
EXIT_TIME = "10:59"
ENTRY_HOUR = 10
ENTRY_MINUTE = 29
START_BAR_END = 10 * 60 + 30  # minutes after midnight: end of the 10:00-10:30 bar
END_BAR_END = 11 * 60         # end of the 10:30-11:00 bar
SIGNAL_SESSIONS = 20
MIN_VALID = 15
MIN_ELIGIBLE = 5
N_SIDE = 2
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["FXE", "FXB", "FXA", "FXY", "FXF", "FXC"]
    rebalance = "I"
    decision_times = [ENTRY_TIME, EXIT_TIME]
    bar = "30Min"
    fields = ["close"]
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.time.hour != ENTRY_HOUR or ctx.time.minute != ENTRY_MINUTE:
            return {}

        days = prices.index.normalize()
        prior = days[days < ctx.time.normalize()].unique()[-SIGNAL_SESSIONS:]
        if len(prior) < SIGNAL_SESSIONS:
            return {}

        minutes = prices.index.hour * 60 + prices.index.minute
        is_start = minutes == START_BAR_END
        is_end = minutes == END_BAR_END
        start = prices.loc[is_start].set_axis(days[is_start], axis=0).reindex(prior)
        end = prices.loc[is_end].set_axis(days[is_end], axis=0).reindex(prior)
        returns = end / start - 1.0

        valid = returns.notna().sum()
        signal = returns.mean()
        eligible = [t for t in self.universe if valid[t] >= MIN_VALID]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        # sorted() is stable, so ties keep the universe order.
        ranked = sorted(eligible, key=lambda t: -float(signal[t]))
        target = {t: LEG_WEIGHT for t in ranked[:N_SIDE]}
        target.update({t: -LEG_WEIGHT for t in ranked[-N_SIDE:]})
        return target
