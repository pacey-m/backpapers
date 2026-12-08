"""Pre-FOMC equity duration spread (growth minus value).

Paper: Xiao, S. (2026), "Duration-Driven Returns and Institutional
Constraints", SSRN Working Paper. doi:10.2139/ssrn.7745098

Rules (meta.json "rules"):
1. Hard-code the list of scheduled FOMC statement dates (the second day of each
   scheduled two-day meeting) from 2015 onward. Exclude unscheduled or
   emergency meetings, and exclude the cancelled March 2020 meeting.
2. For each announcement date A, define the holding window as the five NYSE
   sessions strictly before A, from session A-5 to session A-1. Exposure
   should earn the returns from the close of A-6 to the close of A-1.
3. Trades fill at the next session's close. Therefore, on the decision date
   that is session A-7 (seven sessions before A), set target weights to
   IWF +1.0 and IWD -1.0, which fill at the close of A-6.
4. On the decision date that is session A-2, set target weights to IWF 0 and
   IWD 0, which fill at the close of A-1, so the announcement day itself is
   not held.
5. On all other days return 'no change'. Outside the windows the portfolio is
   entirely in cash, which earns nothing.
6. Session counts use the NYSE trading calendar. If A is not a trading
   session, use the next trading session as A.

Implementation notes
* `prices` only reaches back in time, so future sessions are counted with
  numpy business days minus a hard-coded list of NYSE full-day holidays
  (2015-2027, including the closures for President Bush (2018-12-05) and
  President Carter (2025-01-09)).
* n = number of NYSE sessions after t up to and including the next
  announcement A (sessions in (t, A]). n == 7 is the entry decision (A-7) and
  n == 2 is the exit decision (A-2).
* Entry happens only on the A-7 decision, as rule 3 says. As a safety net
  against a calendar mismatch, an open position is closed on any day that is
  outside the 2 < n <= 7 window (in a correct calendar this only fires at
  n == 2, which is rule 4). Every other day returns None ("no change").
* The 2027 dates are the Fed's tentative schedule; after the last listed
  date the strategy closes any position and stays in cash. Keep the list
  updated for live tracking.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWF"
SHORT_TICKER = "IWD"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0
ENTRY_N = 7   # decide at A-7, fill at the close of A-6
EXIT_N = 2    # decide at A-2, fill at the close of A-1

NYSE_HOLIDAYS = np.array([
    "2015-01-01", "2015-01-19", "2015-02-16", "2015-04-03", "2015-05-25",
    "2015-07-03", "2015-09-07", "2015-11-26", "2015-12-25",
    "2016-01-01", "2016-01-18", "2016-02-15", "2016-03-25", "2016-05-30",
    "2016-07-04", "2016-09-05", "2016-11-24", "2016-12-26",
    "2017-01-02", "2017-01-16", "2017-02-20", "2017-04-14", "2017-05-29",
    "2017-07-04", "2017-09-04", "2017-11-23", "2017-12-25",
    "2018-01-01", "2018-01-15", "2018-02-19", "2018-03-30", "2018-05-28",
    "2018-07-04", "2018-09-03", "2018-11-22", "2018-12-05", "2018-12-25",
    "2019-01-01", "2019-01-21", "2019-02-18", "2019-04-19", "2019-05-27",
    "2019-07-04", "2019-09-02", "2019-11-28", "2019-12-25",
    "2020-01-01", "2020-01-20", "2020-02-17", "2020-04-10", "2020-05-25",
    "2020-07-03", "2020-09-07", "2020-11-26", "2020-12-25",
    "2021-01-01", "2021-01-18", "2021-02-15", "2021-04-02", "2021-05-31",
    "2021-07-05", "2021-09-06", "2021-11-25", "2021-12-24",
    "2022-01-17", "2022-02-21", "2022-04-15", "2022-05-30", "2022-06-20",
    "2022-07-04", "2022-09-05", "2022-11-24", "2022-12-26",
    "2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29",
    "2023-06-19", "2023-07-04", "2023-09-04", "2023-11-23", "2023-12-25",
    "2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29", "2024-05-27",
    "2024-06-19", "2024-07-04", "2024-09-02", "2024-11-28", "2024-12-25",
    "2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18",
    "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27",
    "2025-12-25",
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25",
    "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31",
    "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
], dtype="datetime64[D]")

FOMC_DATES = np.array([
    "2015-01-28", "2015-03-18", "2015-04-29", "2015-06-17", "2015-07-29",
    "2015-09-17", "2015-10-28", "2015-12-16",
    "2016-01-27", "2016-03-16", "2016-04-27", "2016-06-15", "2016-07-27",
    "2016-09-21", "2016-11-02", "2016-12-14",
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14", "2017-07-26",
    "2017-09-20", "2017-11-01", "2017-12-13",
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13", "2018-08-01",
    "2018-09-26", "2018-11-08", "2018-12-19",
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19", "2019-07-31",
    "2019-09-18", "2019-10-30", "2019-12-11",
    "2020-01-29", "2020-04-29", "2020-06-10", "2020-07-29", "2020-09-16",
    "2020-11-05", "2020-12-16",
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28",
    "2021-09-22", "2021-11-03", "2021-12-15",
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27",
    "2022-09-21", "2022-11-02", "2022-12-14",
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26",
    "2023-09-20", "2023-11-01", "2023-12-13",
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31",
    "2024-09-18", "2024-11-07", "2024-12-18",
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30",
    "2025-09-17", "2025-10-29", "2025-12-10",
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29",
    "2026-09-16", "2026-10-28", "2026-12-09",
    "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28",
    "2027-09-22", "2027-10-27", "2027-12-08",
], dtype="datetime64[D]")

# Rule 6: an announcement on a non-session moves to the next NYSE session.
FOMC_SESSIONS = np.busday_offset(FOMC_DATES, 0, roll="forward",
                                 holidays=NYSE_HOLIDAYS)


class Strategy(BaseStrategy):
    universe = ["IWF", "IWD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_position = any(abs(ctx.holdings.get(t, 0.0)) > 0.0 for t in self.universe)
        flat = {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}

        today = np.datetime64(ctx.date.strftime("%Y-%m-%d"), "D")
        upcoming = FOMC_SESSIONS[FOMC_SESSIONS > today]
        if len(upcoming) == 0:
            return flat if in_position else None

        announcement = upcoming[0]
        # Sessions in (today, announcement]
        n = int(np.busday_count(today + np.timedelta64(1, "D"),
                                announcement + np.timedelta64(1, "D"),
                                holidays=NYSE_HOLIDAYS))

        if n == ENTRY_N and not in_position:
            return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
        if in_position and not (EXIT_N < n <= ENTRY_N):
            return flat
        return None
