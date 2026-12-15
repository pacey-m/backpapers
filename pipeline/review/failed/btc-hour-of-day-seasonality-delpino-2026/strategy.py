"""BTC hour-of-day seasonality: long the best UTC hours.

Paper: Del Pino, M. M. (2026), "What Survives? A Pre-registered Evaluation of
30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs,
Multiple Testing and Survivorship Controls", SSRN 7745838.
doi:10.2139/ssrn.7745838

Rules (meta.json "rules"):
1. Use 60-minute BTC-USD bars (Coinbase, UTC). Hourly bar h covers
   [h:00, h+1:00) UTC and its return is close/previous close - 1.
2. Decision times are every full UTC hour: 01:00, 02:00, ..., 23:00 and
   'close' (24:00 = 00:00 of the next day). Orders fill one minute later.
3. At each decision time t, the target hour is the one starting at t (for
   'close', hour 00).
4. For each of the 24 UTC hours of the day, compute the mean hourly return of
   that hour over the last 180 complete days available before t. This is the
   trailing seasonal mean.
5. Rank the 24 hours by the trailing seasonal mean and select the top 4.
6. If the target hour is among the top 4, set the BTC-USD weight to +1.0 for
   that hour. Otherwise set it to 0.0 (cash).
7. Never short and never use leverage. Cash earns nothing.
8. Consecutive selected hours simply keep the position, with no trade if the
   weight does not change.

Implementation notes
* Bars are indexed by END time, so a bar's hour of day and UTC date are taken
  from its start (end - 1 hour). The bar ending 24:00 is hour 23 of that day.
* An hourly return uses the previous bar's close only if that bar ends exactly
  where this one starts; after a data gap the return is left out (no
  multi-hour return is attributed to a single hour).
* "Complete days before t" = UTC dates strictly before the date of the target
  hour. At an hourly decision on day D that is D-1 and earlier; at 'close'
  (target = hour 00 of D+1) day D is complete and included. Hours of the
  current day are not used. The 180 most recent such dates with data are used.
* If fewer than 90 complete days are available, stay flat (extraction note).
* Ties in the ranking are broken by the earlier hour. An hour with no data in
  the window cannot be selected.
* If the target weight equals the current state (long vs flat), return None so
  nothing is traded; a held position is not re-levered back to exactly 1.0.
* lookback = 4400 hourly bars covers 181+ days of history.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WINDOW_DAYS = 180
MIN_DAYS = 90
TOP_N = 4
LONG_WEIGHT = 1.0
ONE_HOUR = pd.Timedelta(hours=1)


def _naive_utc(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    if idx.tz is not None:
        return idx.tz_convert("UTC").tz_localize(None)
    return idx


def _naive_ts(ts: pd.Timestamp) -> pd.Timestamp:
    if ts.tz is not None:
        return ts.tz_convert("UTC").tz_localize(None)
    return ts


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = [f"{h:02d}:00" for h in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["close"]
    lookback = 4400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        ends = _naive_utc(pd.DatetimeIndex(closes.index))

        # Start of the target hour and its hour of day.
        if ctx.is_close or ctx.time is None:
            target_start = ends[-1].ceil("D") if len(ends) else None
        else:
            target_start = _naive_ts(pd.Timestamp(ctx.time)).floor("h")
        if target_start is None:
            return self._target(0.0, ctx)
        target_hour = int(target_start.hour)
        cutoff_day = target_start.normalize()

        # Hourly returns, only between consecutive bars.
        values = closes.to_numpy(dtype=float)
        rets = np.full(len(values), np.nan)
        if len(values) > 1:
            consecutive = (ends[1:] - ends[:-1]) == ONE_HOUR
            r = values[1:] / values[:-1] - 1.0
            rets[1:] = np.where(consecutive, r, np.nan)
        starts = ends - ONE_HOUR
        table = pd.DataFrame(
            {"day": starts.normalize(), "hour": starts.hour, "ret": rets}
        )
        table = table[(table["day"] < cutoff_day) & np.isfinite(table["ret"])]

        days = np.sort(table["day"].unique())
        if len(days) < MIN_DAYS:
            return self._target(0.0, ctx)
        window = days[-WINDOW_DAYS:]
        table = table[table["day"].isin(window)]

        means = table.groupby("hour")["ret"].mean()
        ranked = sorted(
            (int(h) for h in means.index if np.isfinite(means[h])),
            key=lambda h: (-float(means[h]), h),
        )
        selected = set(ranked[:TOP_N])
        target = LONG_WEIGHT if target_hour in selected else 0.0
        return self._target(target, ctx)

    @staticmethod
    def _target(target: float, ctx: Context) -> dict[str, float] | None:
        held = float(ctx.holdings.get(TICKER, 0.0)) > 0.0
        if held == (target > 0.0):
            return None
        return {TICKER: float(target)}
