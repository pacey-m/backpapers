"""Illiquidity premium across country ETFs.

Paper: Amihud, Y. (2002), "Illiquidity and stock returns: cross-section and
time-series effects", Journal of Financial Markets 5(1), 31-56.
doi:10.1016/s1386-4181(01)00024-6

Rules (meta.json "rules"):
1. Universe: EWJ, EWG, EWU, EWC, EWA, EWH, EWS, EWL, EWP, EWI, EWQ, EWD, EWN,
   EWK, EWO, EWW, EWZ, EWY, EWT, EWM and EZA, using one-day bars (regular-hours
   close and volume).
2. The strategy is called once a day at the close. It acts only on the first
   session of each calendar month; on all other days it returns no change.
   Orders fill one bar later, at the next session's open.
3. The signal uses only bars up to and including the last session of the
   previous month.
4. For each ETF and each of the last 252 sessions in that window, compute the
   daily return r = close / previous close - 1 and the dollar volume =
   close x volume. The daily illiquidity is |r| / dollar volume.
5. Skip days with a missing price, zero or missing volume, or an absolute return
   above 35% (treated as a split or data error).
6. An ETF's score is the mean of its daily illiquidity over the valid days. It
   needs at least 200 valid days to be ranked.
7. Rank the eligible ETFs by score. Let n be the number of eligible ETFs divided
   by 3, rounded down (7 when all 21 are eligible). Break ties by ticker in
   alphabetical order.
8. Go long the n ETFs with the highest score (most illiquid), each with weight
   +1/n, and short the n ETFs with the lowest score (most liquid), each with
   weight -1/n. Gross exposure is 200% and net exposure is zero. All other ETFs
   have weight 0.
9. If fewer than 6 ETFs are eligible, hold no positions.
10. Between monthly decisions the positions are left unchanged.

Implementation notes
* The first session of a month is ctx.session_of_month == 1. The engine's forced
  initial decision is treated like any other day, so there is no position until
  the first month start.
* The signal window is every bar dated before the decision month, cut to its
  last 253 rows (252 returns). If fewer rows exist, what there is is used,
  subject to the 200 valid-day minimum. lookback = 254 covers those 253 closes
  plus the decision day's bar.
* Prices are the engine's adjusted closes (volume is split-adjusted), and the
  dollar volume is computed from them.
* Ties are resolved in one ranking (score descending, then ticker): the longs are
  its first n names and the shorts its last n, so the two never overlap.
* Weights are multiplied by 0.999999 only so that floating-point rounding cannot
  push gross exposure above the 200% limit.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_SESSIONS = 252
MIN_VALID_DAYS = 200
MAX_ABS_RETURN = 0.35
BUCKETS = 3
MIN_ELIGIBLE = 6
ROUNDING_GUARD = 0.999999


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWL", "EWP", "EWI", "EWQ",
        "EWD", "EWN", "EWK", "EWO", "EWW", "EWZ", "EWY", "EWT", "EWM", "EZA",
    ]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["close", "volume"]
    lookback = SIGNAL_SESSIONS + 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.session_of_month != 1:
            return None

        bar_month = prices.index.year * 12 + prices.index.month
        decision_month = ctx.date.year * 12 + ctx.date.month
        window = prices.loc[bar_month < decision_month].iloc[-(SIGNAL_SESSIONS + 1):]

        close = window["close"]
        volume = window["volume"]
        returns = (close / close.shift(1) - 1.0).iloc[1:]
        dollar_volume = (close * volume).iloc[1:]

        # Comparisons with NaN are False, so missing prices and volumes are skipped.
        valid = (returns.abs() <= MAX_ABS_RETURN) & (dollar_volume > 0.0)
        illiquidity = (returns.abs() / dollar_volume).where(valid)
        score = illiquidity.mean()
        valid_days = illiquidity.count()

        eligible = [t for t in self.universe if valid_days[t] >= MIN_VALID_DAYS]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        ranked = sorted(eligible, key=lambda t: (-float(score[t]), t))
        n = len(ranked) // BUCKETS
        size = ROUNDING_GUARD / n

        target = {t: size for t in ranked[:n]}
        target.update({t: -size for t in ranked[-n:]})
        return target
