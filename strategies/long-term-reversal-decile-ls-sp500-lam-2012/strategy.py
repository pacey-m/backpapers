"""Long-term overreaction reversal: decile long-short on S&P 500 stocks.

Paper: Lam, K., Liu, T. and Wong, W.-K. (2012), "A New Pseudo-Bayesian Model
with Implications for Financial Anomalies and Investors' Behavior", Journal of
Behavioral Finance. doi:10.1080/15427560.2012.680993

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time).
2. Decision date: last session of each month. For each member with a valid
   close at both t-500 and t-250 sessions (t = decision date), compute
   signal = close[t-250] / close[t-500] - 1. Drop stocks with missing data.
3. Rank stocks by signal. Long the bottom decile (lowest signal), short the
   top decile (highest signal), at least 1 stock per leg.
4. Weights: each long stock +0.5/N_long, each short stock -0.5/N_short, so
   gross exposure is 1.0 and net is about 0.
5. Hold until next month-end, then recompute and rebalance fully.

Implementation notes
* Sessions are counted by position in the window: t is the last row,
  t-250 is ``iloc[-251]`` and t-500 is ``iloc[-501]``, so lookback = 501.
  If the window is shorter than 501 rows, no signal can be computed and the
  portfolio is flat.
* A stock needs a finite, positive close at t-500 and a finite close at t-250;
  others are dropped.
* Decile size = max(1, floor(0.1 * n)) where n is the number of stocks with a
  valid signal. With fewer than 2 valid stocks the two legs would overlap, so
  the portfolio is flat.
* Ties in the ranking are broken by ticker (alphabetical) for determinism.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with t = that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 250          # end of formation window: t-250
FORMATION_END = 500  # start of formation window: t-500
DECILE = 0.10
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = FORMATION_END + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION_END + 1:
            return {}
        recent = prices.iloc[-(SKIP + 1)]
        old = prices.iloc[-(FORMATION_END + 1)]
        valid = np.isfinite(recent) & np.isfinite(old) & (old > 0)
        signal = (recent[valid] / old[valid] - 1.0)
        signal = signal[np.isfinite(signal)]
        n = len(signal)
        if n < 2:
            return {}
        k = max(1, int(math.floor(n * DECILE)))
        ranked = (
            pd.DataFrame({"ticker": signal.index.astype(str), "signal": signal.to_numpy()})
            .sort_values(["signal", "ticker"], kind="mergesort")
        )
        longs = list(ranked["ticker"].iloc[:k])
        shorts = list(ranked["ticker"].iloc[-k:])
        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_GROSS / len(longs)
        for t in shorts:
            out[t] = -LEG_GROSS / len(shorts)
        return out
