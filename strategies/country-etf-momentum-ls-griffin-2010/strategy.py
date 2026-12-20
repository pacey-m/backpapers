"""Country ETF 12-1 momentum long-short.

Paper: Griffin, J. M., Kelly, P. J. and Nardari, F. (2010), "Do Market
Efficiency Measures Yield Correct Inferences? A Comparison of Developed and
Emerging Markets", Review of Financial Studies 23(8), 3225-3277.
doi:10.1093/rfs/hhq044

Rules (meta.json "rules"):
1. Universe: the 27 listed ETFs, each representing one country (SPY for the
   US). Only ETFs with a valid price history for the full lookback at the
   decision date are ranked.
2. At each month-end (last NYSE session of the month), take the adjusted close
   of each ETF at that month-end, at the previous month-end (t-1) and 12
   month-ends earlier (t-12).
3. Signal = close(t-1) / close(t-12) - 1, which is the 12-month return
   skipping the most recent month.
4. Rank ETFs by the signal. Go long the top 5 at +0.20 each and short the
   bottom 5 at -0.20 each. Gross exposure is 2.0 and net exposure is 0.
5. All other ETFs get weight 0. Rebalance fully at each month-end and trade at
   the next session's close. If fewer than 12 ETFs have valid signals, hold no
   positions.

Implementation notes
* Month-end closes are the last row of each calendar month in the window (taken
  by row position, so a missing price stays missing rather than being replaced
  by an earlier close). The decision date's row is the latest "month-end"
  (t); the engine's forced first decision is not a month-end, and there the
  latest close stands in for it.
* "Valid price history for the full lookback" is read as: the ETF has a finite,
  positive close on every session from the t-12 month-end through t.
* lookback = 300 sessions (about 14 months) always contains the 13 month-ends
  needed (t, t-1, ..., t-12).
* Ties in the signal are broken by ticker name, so the output is deterministic.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_BACK = 12
N_SIDE = 5
LEG_WEIGHT = 0.20
MIN_VALID = 12


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWY",
        "EWT", "EWZ", "EWW", "EWQ", "EWP", "EWI", "EWL", "EWD", "EWN",
        "EWK", "EZA", "EWM", "TUR", "THD", "INDA", "EPOL", "ECH", "EIDO",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = np.asarray(prices.index.to_period("M"))
        is_last = np.append(periods[1:] != periods[:-1], True)
        month_end = prices.loc[is_last]
        if len(month_end) < MONTHS_BACK + 1:
            return {}

        start_date = month_end.index[-(MONTHS_BACK + 1)]
        window = prices.loc[prices.index >= start_date]
        prev = month_end.iloc[-2]
        old = month_end.iloc[-(MONTHS_BACK + 1)]

        signals: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in window.columns:
                continue
            col = window[t].to_numpy(dtype=float)
            if not (np.all(np.isfinite(col)) and np.all(col > 0.0)):
                continue
            sig = float(prev[t]) / float(old[t]) - 1.0
            if math_isfinite(sig):
                signals.append((sig, t))

        if len(signals) < MIN_VALID:
            return {}

        ranked = sorted(signals, key=lambda x: (-x[0], x[1]))
        longs = [t for _, t in ranked[:N_SIDE]]
        shorts = [t for _, t in sorted(signals, key=lambda x: (x[0], x[1]))[:N_SIDE]]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        return out


def math_isfinite(x: float) -> bool:
    return bool(np.isfinite(x))
