"""FOMC-window currency exposure long-short (FOMC days only).

Paper: Antolin-Diaz, J., Cenedese, G., Han, S. and Sarno, L. (2026),
"U.S. Interest Rate Surprises and Currency Returns", Review of Financial
Studies. doi:10.1093/rfs/hhag109

Rules (meta.json "rules"):
1. Universe: the nine pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK. Define each non-USD currency's USD
   return as the pair's daily return for EUR, GBP, AUD, NZD and as minus the
   pair's daily return for JPY, CHF, CAD, NOK, SEK.
2. FOMC calendar: use a hardcoded list of the scheduled FOMC statement dates
   (second day of each meeting) from 2015 to 2026. For each FOMC date F, the
   FOMC-window return of a currency is its USD return from the reference rate
   on F to the reference rate on the next weekday, because the ECB fix is
   taken before the 14:00 ET announcement. If F falls on a non-session day,
   skip it.
3. Exposure signal: on each decision date, take the most recent 24 FOMC
   windows that have fully completed. For each currency, regress its window
   returns on the equal-weight average of the nine currencies' window returns
   (the dollar factor), with an intercept. The slope is the currency's
   exposure beta. At least 12 completed windows are required, otherwise hold
   no position.
4. Trading: the strategy decides daily. If the next weekday session after the
   decision date is an FOMC date, rank the nine betas and set weights of +1/3
   on each of the 3 highest-beta currencies and -1/3 on each of the 3
   lowest-beta currencies. Convert to pair weights (long JPY etc. means a
   negative weight on USD_JPY). Gross exposure is 2.
5. Because trades execute at the next session's close, the position is opened
   at the FOMC-day close. On the FOMC date itself the decision is all-zero
   weights, so the position is closed at the following session's close. The
   strategy holds nothing on all other days.
6. Betas on a decision date use only windows that ended on or before that
   date, so the ranking contains no look-ahead.

Implementation notes
* The window return uses the row for F in ``prices`` and the next row (the
  next weekday on the 24/5 forex calendar). A window counts as completed only
  if that next row exists and is dated on or before the decision date; F
  missing from ``prices`` is skipped.
* lookback = 700 weekdays (about 2.7 years, roughly 21 windows), so in
  practice all available completed windows (up to 24) are used; the
  12-window minimum still applies.
* The scheduled 17-18 March 2020 meeting was cancelled (replaced by the
  unscheduled 15 March action), so it is not in the list; unscheduled
  meetings are not included.
* The "next weekday" after the decision date is computed on the calendar
  (Friday -> Monday). Every weekday is a forex session.
* Every non-entry day returns all-zero weights immediately (no computation);
  unchanged zero positions trade nothing.
* Dates are compared as calendar days (numpy datetime64[D]), fully vectorised.
* Ties in beta are broken deterministically by the currency order of
  ``universe``. If the dollar factor has zero variance or any beta is not
  finite, the strategy holds nothing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_WINDOWS = 24
MIN_WINDOWS = 12
N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0

# Pair -> sign converting the pair return into the currency's USD return.
SIGNS = {
    "EUR_USD": 1.0,
    "GBP_USD": 1.0,
    "AUD_USD": 1.0,
    "NZD_USD": 1.0,
    "USD_JPY": -1.0,
    "USD_CHF": -1.0,
    "USD_CAD": -1.0,
    "USD_NOK": -1.0,
    "USD_SEK": -1.0,
}
TICKERS = list(SIGNS)
SIGN_ARR = np.array([SIGNS[t] for t in TICKERS], dtype=float)

FOMC_STRINGS = [
    # 2015
    "2015-01-28", "2015-03-18", "2015-04-29", "2015-06-17",
    "2015-07-29", "2015-09-17", "2015-10-28", "2015-12-16",
    # 2016
    "2016-01-27", "2016-03-16", "2016-04-27", "2016-06-15",
    "2016-07-27", "2016-09-21", "2016-11-02", "2016-12-14",
    # 2017
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14",
    "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
    # 2018
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13",
    "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    # 2019
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19",
    "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    # 2020 (scheduled 18 March meeting cancelled)
    "2020-01-29", "2020-04-29", "2020-06-10",
    "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
    # 2021
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16",
    "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
    # 2022
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15",
    "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
    # 2023
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14",
    "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
    # 2024
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12",
    "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    # 2025
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
    "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    # 2026
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17",
    "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
]
FOMC_DAYS = np.array(FOMC_STRINGS, dtype="datetime64[D]")
ONE_DAY = np.timedelta64(1, "D")


def _day(ts) -> np.datetime64:
    """Calendar day of a timestamp (time zone, if any, dropped)."""
    t = pd.Timestamp(ts)
    if t.tzinfo is not None:
        t = t.tz_localize(None)
    return np.datetime64(t.date(), "D")


def _index_days(index: pd.Index) -> np.ndarray:
    idx = pd.DatetimeIndex(index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    return idx.to_numpy().astype("datetime64[D]")


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in TICKERS}
        today = _day(ctx.date)
        next_wd = np.busday_offset(today + ONE_DAY, 0, roll="forward")
        if not bool(np.any(FOMC_DAYS == next_wd)):
            return flat

        days = _index_days(prices.index)
        n = len(days)
        if n < 2:
            return flat

        # Row of each FOMC date in prices (days is sorted ascending).
        pos = np.searchsorted(days, FOMC_DAYS)
        found = pos < n
        found[found] = days[pos[found]] == FOMC_DAYS[found]
        starts = pos[found]
        starts = starts[starts + 1 < n]
        starts = starts[days[starts + 1] <= today]
        starts = starts[-MAX_WINDOWS:]
        if len(starts) < MIN_WINDOWS:
            return flat

        px = prices[TICKERS].to_numpy(dtype=float)
        r = (px[starts + 1] / px[starts] - 1.0) * SIGN_ARR[None, :]
        if not np.all(np.isfinite(r)):
            return flat
        factor = r.mean(axis=1)
        fc = factor - factor.mean()
        var_f = float((fc ** 2).sum())
        if var_f <= 0.0:
            return flat
        betas = ((r - r.mean(axis=0)) * fc[:, None]).sum(axis=0) / var_f
        if not np.all(np.isfinite(betas)):
            return flat

        order = np.lexsort((np.arange(len(TICKERS)), betas))
        out = dict(flat)
        for k in order[-N_SIDE:]:
            t = TICKERS[int(k)]
            out[t] = float(SIGNS[t] * LEG_WEIGHT)
        for k in order[:N_SIDE]:
            t = TICKERS[int(k)]
            out[t] = float(-SIGNS[t] * LEG_WEIGHT)
        return out
