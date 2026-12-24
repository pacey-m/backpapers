"""European momentum long-short (country ETF proxy for ESG-split momentum).

Paper: Kaiser, L. and Welters, J. (2019), "Risk-mitigating effect of ESG on
momentum portfolios", The Journal of Risk Finance. doi:10.1108/jrf-05-2019-0075

Rules (meta.json "rules"):
1. Universe: EWG, EWU, EWQ, EWI, EWP, EWL, EWN, EWD, EWK, EWO.
2. At each month-end, take the adjusted close of each ETF at that month-end,
   1 month earlier and 12 months earlier (about 21 and 252 sessions).
3. Signal = close(t-1 month) / close(t-12 months) - 1, which skips the most
   recent month.
4. Rank the ETFs by signal. Go long the top 3 at weight +1/3 each and short the
   bottom 3 at weight -1/3 each. Gross exposure is 2 and net exposure is 0.
5. Hold until the next month-end, then recompute. All other ETFs get weight 0.
   If fewer than 6 ETFs have valid signals, hold no positions.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month in
  the window (taken at that exact session, so a missing price stays missing
  rather than being filled from an earlier day). The decision date is the last
  row; "1 month earlier" is the previous month-end close and "12 months
  earlier" is the 12th previous month-end close.
* The engine's forced initial decision is not a month-end; there the latest
  close stands in for the current month-end (it does not enter the signal).
* An ETF with a missing or non-positive price at either signal date is skipped.
* Ties in the ranking are broken by ticker name so the result is deterministic.
* lookback = 300 sessions (about 14 months) always holds 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP_MONTHS = 1
FORMATION_MONTHS = 12
N_SIDE = 3
SIDE_WEIGHT = 1.0 / 3.0
MIN_VALID = 2 * N_SIDE


class Strategy(BaseStrategy):
    universe = ["EWG", "EWU", "EWQ", "EWI", "EWP", "EWL", "EWN", "EWD", "EWK", "EWO"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        dates = prices.index.to_series()
        last_dates = dates.groupby(prices.index.to_period("M")).max()
        month_end = prices.loc[last_dates.to_numpy()]
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        recent = month_end.iloc[-1 - SKIP_MONTHS]
        past = month_end.iloc[-1 - FORMATION_MONTHS]

        signals: dict[str, float] = {}
        for t in self.universe:
            if t not in month_end.columns:
                continue
            p1 = float(recent[t])
            p12 = float(past[t])
            if math.isfinite(p1) and math.isfinite(p12) and p1 > 0.0 and p12 > 0.0:
                signals[t] = p1 / p12 - 1.0

        if len(signals) < MIN_VALID:
            return {}

        ranked = sorted(signals, key=lambda t: (-signals[t], t))
        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_SIDE]:
            out[t] = SIDE_WEIGHT
        for t in ranked[-N_SIDE:]:
            out[t] = -SIDE_WEIGHT
        return out
