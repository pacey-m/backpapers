"""Same half-hour continuation across sector ETFs.

Paper: Heston, S. L., Korajczyk, R. A. and Sadka, R. (2010), "Intraday Patterns
in the Cross-section of Stock Returns", Journal of Finance 65(4), 1369-1407.
doi:10.1111/j.1540-6261.2010.01573.x

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY. Use 30-minute bars.
   The strategy is called twice a day, at 10:00 and at 10:30 US Eastern.
2. Signal, computed at 10:00 on day t: for each ETF, take the 10:00-10:30 bar
   return (close of the 10:30 bar divided by close of the 10:00 bar, minus 1)
   on each of the previous 20 trading days (t-1 to t-20), and average these 20
   values. Today's 10:30 bar is not yet known and is not used.
3. Demean the 20-day averages across the nine ETFs. Rank the demeaned values.
4. At 10:00, go long the 3 ETFs with the highest demeaned signal at weight +1/6
   each (+0.5 in total). Go short the 3 with the lowest at weight -1/6 each
   (-0.5 in total). Gross exposure is 1. The other 3 ETFs have weight 0.
   Orders fill one minute later.
5. At 10:30, close all positions (all weights 0). The strategy holds nothing
   overnight.
6. Skip the day if fewer than 15 of the previous 20 days have data for an
   ETF's 10:00-10:30 bar. Early-close days are treated like normal days if
   both bars exist.

Implementation notes
* Bars are labelled by their END time, so the "10:00 bar" is the 09:30-10:00
  bar and the "10:30 bar" is the 10:00-10:30 bar. A day's return is
  close(10:30-labelled bar) / close(10:00-labelled bar) - 1.
* Only days strictly before the decision date are used. The "previous 20
  trading days" are the last 20 distinct session dates present in the window
  before today; a day where either bar is missing (or NaN) for an ETF counts
  as a missing observation, and the average is over the available days.
* If any ETF has fewer than 15 valid days, the day is skipped (stay flat).
* Ties in the ranking are broken by ticker name, so the result is deterministic.
* lookback = 400 bars (about 30 sessions of 13 bars) always covers 20 prior
  sessions, early-close days included.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_DAYS = 20
MIN_DAYS = 15
N_SIDE = 3
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "I"
    decision_times = ["10:00", "10:30"]
    bar = "30Min"
    fields = ["close"]
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if ctx.time is None:
            return None
        now = pd.Timestamp(ctx.time)

        # 10:30: flatten everything.
        if now.hour == 10 and now.minute == 30:
            return {t: 0.0 for t in self.universe} if ctx.holdings else None
        if not (now.hour == 10 and now.minute == 0):
            return None

        idx = pd.DatetimeIndex(prices.index)
        if idx.tz is not None:
            now = now.tz_localize(idx.tz) if now.tz is None else now.tz_convert(idx.tz)
        elif now.tz is not None:
            now = now.tz_localize(None)
        today = now.normalize()

        days = idx.normalize()
        is_1000 = np.asarray((idx.hour == 10) & (idx.minute == 0))
        is_1030 = np.asarray((idx.hour == 10) & (idx.minute == 30))

        c1000 = prices.loc[is_1000, self.universe].set_axis(days[is_1000], axis=0)
        c1030 = prices.loc[is_1030, self.universe].set_axis(days[is_1030], axis=0)
        c1000 = c1000[~c1000.index.duplicated(keep="last")]
        c1030 = c1030[~c1030.index.duplicated(keep="last")]

        prior_days = pd.DatetimeIndex(days[days < today].unique()).sort_values()
        window = prior_days[-N_DAYS:]
        if len(window) == 0:
            return {t: 0.0 for t in self.universe} if ctx.holdings else None

        ret = c1030.reindex(window) / c1000.reindex(window) - 1.0
        ret = ret.replace([np.inf, -np.inf], np.nan)
        counts = ret.notna().sum()
        if (counts < MIN_DAYS).any():
            return {t: 0.0 for t in self.universe} if ctx.holdings else None

        signal = ret.mean()
        demeaned = signal - signal.mean()

        ranked = sorted(self.universe, key=lambda t: (float(demeaned[t]), t))
        shorts = ranked[:N_SIDE]
        longs = ranked[-N_SIDE:]

        out: dict[str, float | None] = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        return out
