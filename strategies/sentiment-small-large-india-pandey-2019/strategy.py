"""India sentiment-conditioned small-minus-large ETF spread.

Paper: Pandey, P. and Sehgal, S. (2019), "Investor sentiment and its role in
asset pricing: An empirical study for India", IIMB Management Review.
doi:10.1016/j.iimb.2019.03.009

Rules (meta.json "rules"):
1. At each month-end, take the INDA close and compute its trailing 126-session
   (about 6-month) return.
2. Compute the same 126-session return at every session in the available
   history (up to about 700 sessions). Sentiment is the percentile rank of
   today's value within that history.
3. If the percentile is above 50% (optimistic sentiment): weight SMIN at -0.5
   and INDA at +0.5.
4. If the percentile is 50% or below (pessimistic sentiment): weight SMIN at
   +0.5 and INDA at -0.5.
5. Hold until the next month-end. Gross exposure is 1.0. If fewer than 300
   sessions of history are available, hold no positions.

Implementation notes
* "Available history" is the ``prices`` window (lookback = 700 sessions). The
  rolling 126-session return is computed at every session where it is defined
  (sessions 127 onward of the window), today's value included.
* Percentile = fraction of those historical returns that are less than or
  equal to today's return (today's value counts itself), as in the extraction
  notes.
* "Fewer than 300 sessions of history" is read as fewer than 300 rows of INDA
  prices in the window; then the strategy returns no positions.
* The engine's forced initial decision (not a month-end) uses the latest close
  in the same way.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RET_WINDOW = 126
MIN_HISTORY = 300
THRESHOLD = 0.5
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["SMIN", "INDA"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        inda = prices["INDA"].dropna()
        if len(inda) < MIN_HISTORY:
            return {}
        rets = (inda / inda.shift(RET_WINDOW) - 1.0).dropna()
        if rets.empty:
            return {}
        current = float(rets.iloc[-1])
        percentile = float((rets <= current).mean())
        if percentile > THRESHOLD:
            return {"SMIN": -LEG, "INDA": LEG}
        return {"SMIN": LEG, "INDA": -LEG}
