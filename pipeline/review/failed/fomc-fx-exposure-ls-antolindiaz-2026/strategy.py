"""FOMC exposure long-short in G10 currencies.

Paper: Antolin-Diaz, J., Cenedese, G., Han, S. and Sarno, L. (2026),
"U.S. Interest Rate Surprises and Currency Returns", Review of Financial
Studies. doi:10.1093/rfs/hhag109

Rules (meta.json "rules"):
1. Universe: nine G10 currencies against USD (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK). For each currency, compute its daily log return in dollar
   terms: use log(P_t/P_{t-1}) for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and
   -log(P_t/P_{t-1}) for the USD_xxx pairs.
2. FOMC events: use a hard-coded list of scheduled FOMC statement dates from
   2015 to 2026. Because the daily reference rate is fixed around 14:15 CET,
   before the 14:00 US Eastern announcement, the announcement return for each
   event is the return from the FOMC-date close to the next weekday's close.
   If the FOMC date is not a session, use the last session on or before it as
   the start.
3. For each event, compute the dollar factor DOL as the equal-weighted average
   of the nine currencies' announcement-window returns.
4. At each month-end, take the most recent 16 FOMC events whose window has
   fully closed by that date (about two years). For each currency, regress its
   announcement-window returns on DOL across these events by OLS with an
   intercept. The slope is the currency's exposure beta.
5. Rank the nine currencies by exposure beta. Go long the 3 currencies with the
   highest beta and short the 3 with the lowest beta, each against USD, at
   weight +1/3 or -1/3 of NAV. Gross exposure is 2. The middle three get 0.
6. Translate each currency weight into pair weights: for EUR, GBP, AUD and NZD
   the pair weight equals the currency weight; for JPY, CHF, CAD, NOK and SEK
   (USD_xxx pairs) the pair weight is the negative of the currency weight.
7. Hold the positions until the next month-end. If fewer than 8 completed FOMC
   events are available, hold no positions.

Implementation notes
* FOMC dates are the second (statement) day of each scheduled meeting.
  Unscheduled meetings (2020-03-03, 2020-03-15) are ignored. The scheduled
  2020-03-17/18 meeting was replaced by the unscheduled 2020-03-15 meeting and
  released no statement, so it is left out.
* The window runs from the close of the last session on or before the FOMC
  date to the close of the next session (the forex calendar has one session
  per weekday, so this is the next weekday). An event counts only if that end
  session is on or before the decision date and lies in the price window.
* The window's log return is log(P_end/P_start), signed into dollar terms
  (equal to the sum of the daily log returns).
* Events where any currency's price is missing are skipped. If DOL has zero
  variance across the events, no positions are held.
* OLS slope with intercept = cov(r, DOL) / var(DOL).
* Ties in beta are broken by alphabetical order of the currency code (the
  ordering is by descending beta, then code; longs are the first three, shorts
  the last three).
* No FOMC dates after 2026 are listed; later decisions use the most recent
  16 listed events.
* Session dates are compared as calendar dates (time of day and time zone
  dropped) with a single vectorised searchsorted over the event list.
* lookback = 700 weekdays (about 2.7 years) holds 16 events comfortably.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_EVENTS = 16
MIN_EVENTS = 8
N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0

# currency code -> (pair, sign converting pair returns into the currency's dollar return)
CURRENCIES = {
    "AUD": ("AUD_USD", 1.0),
    "CAD": ("USD_CAD", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "NZD": ("NZD_USD", 1.0),
    "SEK": ("USD_SEK", -1.0),
}
CODES = sorted(CURRENCIES)
PAIRS = [CURRENCIES[c][0] for c in CODES]
SIGNS = np.array([CURRENCIES[c][1] for c in CODES], dtype=float)

FOMC_DATES = [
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
    # 2020 (scheduled 03-18 meeting superseded by the unscheduled 03-15 one)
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
FOMC_INDEX = pd.DatetimeIndex(FOMC_DATES)


def _session_dates(index: pd.Index) -> pd.DatetimeIndex:
    """Session calendar dates (time zone and time of day dropped)."""
    idx = pd.DatetimeIndex(index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    return idx.normalize()


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        n = len(prices)
        if n < 2:
            return flat

        dates = _session_dates(prices.index)
        first, decision = dates[0], dates[-1]

        events = FOMC_INDEX[(FOMC_INDEX >= first) & (FOMC_INDEX <= decision)]
        if len(events) == 0:
            return flat

        starts = np.asarray(dates.searchsorted(events, side="right"), dtype=int) - 1
        ends = starts + 1
        ok = (starts >= 0) & (ends < n)
        starts, ends = starts[ok], ends[ok]
        if starts.size == 0:
            return flat

        vals = prices[PAIRS].to_numpy(dtype=float, copy=True)
        p0 = vals[starts]
        p1 = vals[ends]
        good = (np.isfinite(p0) & np.isfinite(p1) & (p0 > 0.0) & (p1 > 0.0)).all(axis=1)
        p0, p1 = p0[good], p1[good]
        if p0.shape[0] < MIN_EVENTS:
            return flat

        r = (np.log(p1 / p0) * SIGNS)[-N_EVENTS:]   # events x currencies
        dol = r.mean(axis=1)
        dol_c = dol - dol.mean()
        var = float((dol_c ** 2).sum())
        if not np.isfinite(var) or var <= 0.0:
            return flat
        betas = (r - r.mean(axis=0)).T @ dol_c / var
        if not np.all(np.isfinite(betas)):
            return flat
        beta = {c: float(betas[i]) for i, c in enumerate(CODES)}

        order = sorted(CODES, key=lambda c: (-beta[c], c))
        out = dict(flat)
        for c in order[:N_SIDE]:
            pair, sign = CURRENCIES[c]
            out[pair] = sign * LEG_WEIGHT
        for c in order[-N_SIDE:]:
            pair, sign = CURRENCIES[c]
            out[pair] = -sign * LEG_WEIGHT
        return {t: float(w) for t, w in out.items()}
