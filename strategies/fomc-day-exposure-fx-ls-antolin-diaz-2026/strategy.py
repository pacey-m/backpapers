"""FOMC-day-only G10 currency exposure long-short.

Paper: Antolín-Díaz, J., Cenedese, G., Han, S. and Sarno, L. (2026),
"U.S. Interest Rate Surprises and Currency Returns", Review of Financial
Studies. doi:10.1093/rfs/hhag109

Rules (meta.json "rules"):
1. Universe: nine G10 currencies against USD. A currency's USD return on day t
   is the log change of its USD value, so USD_JPY, USD_CHF, USD_CAD, USD_NOK and
   USD_SEK are sign-inverted.
2. Exposure proxy: on each decision date, compute the beta of each currency's
   daily USD return on the equal-weighted average USD return of the other eight
   currencies, over the last 250 weekdays.
3. FOMC calendar: a hard-coded list of FOMC announcement dates from 2018 to 2026
   (scheduled decision days plus the 2020-03-15 emergency meeting, treated as
   2020-03-16).
4. On a decision date that is an FOMC announcement day, rank the nine betas. Go
   long the top 3 currencies and short the bottom 3, each at weight 1/3 of NAV
   in terms of the currency. Express this as a long position in the pair when
   the currency is the base, and a short position when it is the quote. Gross
   exposure is 2.
5. On every other day, target weights are all zero. A position opened at the
   announcement-day decision (executed at the next session's close per engine
   convention) is therefore closed on the following decision date, so each
   trade is held about one weekday.
6. Rebalance daily. No positions are held outside FOMC windows, and the rest of
   the capital is idle.

Implementation notes
* FOMC dates are the second (statement) day of each scheduled meeting. The
  unscheduled 2020-03-03 cut is not included (the rules list only scheduled
  days plus the 2020-03-15 emergency meeting); the scheduled 2020-03-17/18
  meeting was not held. A date that is not a forex session (a weekend) maps to
  the next weekday, so 2020-03-15 (Sunday) becomes 2020-03-16.
* Beta = cov(r_i, f_i) / var(f_i), where f_i is the equal-weighted mean of the
  other eight currencies' USD log returns, over the last 250 daily returns.
  Rows with any missing price are dropped; if fewer than 200 returns remain,
  or the factor variance is zero, the event is skipped (all-zero weights).
* Ties in the beta ranking are broken by ticker name.
* Carry is earned/paid by the engine on open positions; the signal ignores it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
MIN_OBS = 200
N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0

# Pairs where the currency is the base (X_USD) vs the quote (USD_X).
BASE_PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
QUOTE_PAIRS = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]

FOMC_DATES_RAW = [
    # 2018
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13",
    "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    # 2019
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19",
    "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    # 2020 (2020-03-15 emergency meeting, mapped to the next weekday)
    "2020-01-29", "2020-03-15", "2020-04-29", "2020-06-10",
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


def _to_session(day: pd.Timestamp) -> pd.Timestamp:
    """Map a calendar date to the forex session on or after it (weekdays only)."""
    dow = day.day_of_week
    if dow == 5:
        return day + pd.Timedelta(days=2)
    if dow == 6:
        return day + pd.Timedelta(days=1)
    return day


FOMC_SESSIONS = frozenset(_to_session(pd.Timestamp(d)) for d in FOMC_DATES_RAW)


class Strategy(BaseStrategy):
    universe = BASE_PAIRS + QUOTE_PAIRS
    rebalance = "D"
    lookback = 260

    def _zeros(self) -> dict[str, float]:
        return {t: 0.0 for t in self.universe}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date).normalize()
        if today not in FOMC_SESSIONS:
            return self._zeros()

        px = prices[self.universe].dropna()
        logp = np.log(px)
        signs = pd.Series(
            {t: (1.0 if t in BASE_PAIRS else -1.0) for t in self.universe}
        )
        rets = (logp.diff().iloc[1:] * signs).iloc[-WINDOW:]
        if len(rets) < MIN_OBS:
            return self._zeros()

        n = len(self.universe)
        total = rets.sum(axis=1)
        betas: dict[str, float] = {}
        for t in self.universe:
            factor = (total - rets[t]) / (n - 1)
            var_f = float(factor.var())
            if not np.isfinite(var_f) or var_f <= 0.0:
                return self._zeros()
            cov = float(rets[t].cov(factor))
            if not np.isfinite(cov):
                return self._zeros()
            betas[t] = cov / var_f

        ranked = sorted(self.universe, key=lambda t: (-betas[t], t))
        longs = ranked[:N_SIDE]
        shorts = ranked[-N_SIDE:]

        out = self._zeros()
        for t in longs:
            out[t] = float(signs[t] * LEG_WEIGHT)
        for t in shorts:
            out[t] = float(-signs[t] * LEG_WEIGHT)
        return out
