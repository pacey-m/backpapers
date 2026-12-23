"""Short-term underreaction momentum, long-short (pseudo-Bayesian model).

Paper: Lam, K., Liu, T. and Wong, W.-K. (2012), "A New Pseudo-Bayesian Model
with Implications for Financial Anomalies and Investors' Behavior", Journal of
Behavioral Finance. doi:10.1080/15427560.2012.680993

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time).
2. At each month-end, compute each stock's return from the close 126 sessions
   ago to the close 21 sessions ago (6-month formation, skipping the most
   recent month).
3. Drop stocks with missing prices over the window.
4. Rank the remaining stocks by this return. Go long the top 10% (equal
   weight, total +1.0) and short the bottom 10% (equal weight, total -1.0).
5. Hold until the next month-end, then recompute. Gross exposure is 2.0 and
   net exposure is 0.

Implementation notes
* Positional offsets on the daily close matrix: the decision date's close is
  row -1, so "126 sessions ago" is row -127 and "21 sessions ago" is row -22.
* "Missing prices over the window" is read as: any NaN (or non-positive price)
  in the rows from 126 sessions ago up to the decision date. Such stocks are
  dropped before ranking.
* Each side holds floor(0.10 * n) names, n = number of valid stocks. Ties are
  broken by ticker (alphabetical) so the result is deterministic.
* If fewer than 50 stocks are valid (or the window is too short), the strategy
  goes flat (returns {}), following the extraction notes.
* The engine's one forced initial decision is not a month-end; the same rule
  is applied there using the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 126   # sessions back to the formation start
SKIP = 21         # most recent sessions skipped
DECILE = 0.10
MIN_STOCKS = 50
SIDE_TOTAL = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        valid = window.notna().all() & (window > 0).all()
        cols = [c for c in window.columns if bool(valid[c])]
        if len(cols) < MIN_STOCKS:
            return {}

        start = window[cols].iloc[0]
        end = window[cols].iloc[-(SKIP + 1)]
        ret = (end / start - 1.0).astype(float)

        k = int(math.floor(len(cols) * DECILE))
        if k < 1:
            return {}

        frame = pd.DataFrame({"ticker": ret.index.astype(str), "ret": ret.to_numpy()})
        longs = frame.sort_values(["ret", "ticker"], ascending=[False, True]).head(k)["ticker"]
        shorts = frame.sort_values(["ret", "ticker"], ascending=[True, True]).head(k)["ticker"]

        w = SIDE_TOTAL / k
        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = float(w)
        for t in shorts:
            out[str(t)] = float(-w)
        return out
