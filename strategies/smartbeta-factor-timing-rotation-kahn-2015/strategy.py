"""Smart-beta factor timing rotation, hedged with SPY.

Paper: Kahn, R. N. and Lemmon, M. L. (2015), "Smart Beta: The Owner's Manual",
The Journal of Portfolio Management 41(2), 76-83. doi:10.3905/jpm.2015.41.2.076

Rules (meta.json "rules"):
1. Universe: MTUM, QUAL, USMV, VLUE (candidate longs) and SPY (benchmark and
   hedge).
2. At each month-end session, compute each candidate's trailing 12-month total
   return using adjusted closes: close at the decision date divided by the close
   252 sessions earlier, minus 1. Do the same for SPY.
3. Excess return = candidate 12-month return minus SPY 12-month return.
4. Pick the candidate with the highest excess return. If it is negative, still
   hold the best one (always invested).
5. Target weights: +1.0 in the chosen ETF, -1.0 in SPY, 0 in the other three
   ETFs. Gross exposure is 2.
6. Rebalance monthly. Trades execute at the next session's close.
7. If a candidate lacks 253 sessions of history on the decision date, exclude
   it. If fewer than two candidates remain, hold no positions.

Implementation notes
* "The close 252 sessions earlier" is row -253 of the window (the decision
  date's close is row -1), so 253 rows are needed; lookback = 260.
* A candidate "has 253 sessions of history" when its last 253 closes are all
  present and positive. If SPY itself lacks that history, no excess return can be
  computed, so the portfolio holds no positions (simplest reading).
* Ties in excess return are broken by the order of the candidate list.
* A full target vector (all five tickers) is returned at every decision. The
  engine's forced initial decision (not a month-end) uses the same rule on the
  latest close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

CANDIDATES = ["MTUM", "QUAL", "USMV", "VLUE"]
HEDGE = "SPY"
LOOKBACK_SESSIONS = 252
REQUIRED_ROWS = LOOKBACK_SESSIONS + 1
LONG_WEIGHT = 1.0
HEDGE_WEIGHT = -1.0
MIN_CANDIDATES = 2


def _has_history(series: pd.Series) -> bool:
    window = series.iloc[-REQUIRED_ROWS:]
    return len(window) == REQUIRED_ROWS and bool(window.notna().all()) and bool((window > 0).all())


def _trailing_return(series: pd.Series) -> float:
    return float(series.iloc[-1] / series.iloc[-REQUIRED_ROWS] - 1.0)


class Strategy(BaseStrategy):
    universe = ["MTUM", "QUAL", "USMV", "VLUE", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if len(prices) < REQUIRED_ROWS or not _has_history(prices[HEDGE]):
            return target

        eligible = [t for t in CANDIDATES if _has_history(prices[t])]
        if len(eligible) < MIN_CANDIDATES:
            return target

        spy_ret = _trailing_return(prices[HEDGE])
        best = None
        best_excess = 0.0
        for t in eligible:
            excess = _trailing_return(prices[t]) - spy_ret
            if best is None or excess > best_excess:
                best, best_excess = t, excess

        target[best] = LONG_WEIGHT
        target[HEDGE] = HEDGE_WEIGHT
        return target
