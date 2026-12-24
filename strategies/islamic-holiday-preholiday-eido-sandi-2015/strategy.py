"""Pre-Islamic-holiday window in Indonesian equities (EIDO).

Paper: Sandi, D. D. (2015), "Analisis Anomali Holiday Effect terhadap Return
Saham Syariah di Jakarta Islamic Index (JII) Periode 2012-2014", Al-Intaj.
doi:10.29300/aij.v1i1.765

Rules (meta.json "rules"):
1. Use a hardcoded list of holiday dates (Indonesian national holidays,
   approximate civil dates) for Islamic New Year, Eid al-Fitr and Eid al-Adha,
   2017-2026, as given in the notes for the coder.
2. For each holiday date H, find the last NYSE session strictly before H; call
   it E. The window is the 5 sessions ending at E, i.e. sessions E-4 to E
   inclusive.
3. Run daily. The target weight in EIDO is +1.0 on a decision date from E-5
   through E-1 (so the position is bought at the next session's close and held
   across the window). Exit by setting the weight to 0 on the decision date E
   (executed at the next close).
4. At all other times the weight is 0 and the capital stays in cash (no
   interest).
5. Expected time invested: about 15 sessions per year (roughly 6% of the time).
6. If windows from different holidays overlap, hold through the union.

Implementation notes
* Sessions are counted on the NYSE calendar, built with numpy business days
  (Mon-Fri) minus a hardcoded list of NYSE full-day closures 2017-2026
  (including the unscheduled closures of 2018-12-05 and 2025-01-09). The NYSE
  schedule is published in advance, so counting sessions up to E is not
  look-ahead.
* E = the business day strictly before H (if H is a weekend or NYSE holiday,
  the preceding session). On decision date t, k = number of sessions in (t, E].
  The target is 1.0 if 1 <= k <= 5 for any holiday (union of windows), else 0.
* To avoid re-trading drift, the strategy returns None when the current
  position already matches the target (held at 1.0 / flat at 0).
* Holidays outside the data are simply never reached.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
WEIGHT = 1.0
WINDOW_FIRST = 1  # k = sessions from t to E: buy decision from E-5 ...
WINDOW_LAST = 5   # ... through E-1; at E (k = 0) the target is 0

HOLIDAYS = np.array(
    [
        # Eid al-Fitr
        "2017-06-25", "2018-06-15", "2019-06-05", "2020-05-24", "2021-05-13",
        "2022-05-02", "2023-04-22", "2024-04-10", "2025-03-31", "2026-03-20",
        # Eid al-Adha
        "2017-09-01", "2018-08-22", "2019-08-11", "2020-07-31", "2021-07-20",
        "2022-07-10", "2023-06-29", "2024-06-17", "2025-06-06", "2026-05-27",
        # Islamic New Year
        "2017-09-21", "2018-09-11", "2019-09-01", "2020-08-20", "2021-08-10",
        "2022-07-30", "2023-07-19", "2024-07-07", "2025-06-27", "2026-06-16",
    ],
    dtype="datetime64[D]",
)

NYSE_CLOSED = np.array(
    [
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
    ],
    dtype="datetime64[D]",
)

# E for each holiday: the last NYSE session strictly before H.
LAST_SESSIONS = np.busday_offset(HOLIDAYS, -1, roll="forward", holidays=NYSE_CLOSED)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = np.datetime64(ctx.date.date(), "D")
        # Sessions in (t, E] = sessions in [t, E) since both t and E are sessions.
        k = np.busday_count(today, LAST_SESSIONS, holidays=NYSE_CLOSED)
        in_window = bool(np.any((k >= WINDOW_FIRST) & (k <= WINDOW_LAST)))
        target = WEIGHT if in_window else 0.0

        held = float(ctx.holdings.get(TICKER, 0.0)) != 0.0
        if held == in_window:
            return None
        return {TICKER: target}
