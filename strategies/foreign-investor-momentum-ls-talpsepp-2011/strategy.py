"""Foreign-investor style momentum long-short on S&P 500 stocks.

Paper: Talpsepp, T. (2011), "Reverse Disposition Effect of Foreign Investors",
Journal of Behavioral Finance 12(4). doi:10.1080/15427560.2011.606387

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time).
2. Decide on the last session of each month.
3. Signal: for each stock, the total return from the close 126 sessions ago to
   the close 21 sessions ago (6-month formation, skipping the most recent
   month). Skip stocks lacking a full price history over this window.
4. Rank stocks by the signal. Go long the top 10% (decile) and short the
   bottom 10%, with equal weights within each leg.
5. Weights: long leg sums to +1.0 and short leg sums to -1.0 (gross exposure
   2.0, net zero). No cash earns interest.
6. Hold until the next month-end rebalance, when the portfolio is fully
   re-formed.

Implementation notes
* "126 sessions ago" is the row prices.iloc[-127] and "21 sessions ago" is
  prices.iloc[-22] (the last row is the decision date t). lookback = 130
  sessions covers the window.
* "Full price history over this window" means no NaN (and a positive price) in
  any row from 126 to 21 sessions ago; other stocks are skipped.
* From the extraction notes: decile size = floor(n * 0.1), at least 1, where n
  is the number of stocks with a valid signal; if fewer than 50 stocks are
  valid the portfolio is held flat (a data safeguard that does not bind with a
  normal ~500-stock index).
* Ties in the ranking are broken by ticker (alphabetical) so the result is
  deterministic.
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close as date t.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 126   # sessions ago
FORMATION_END = 21      # sessions ago (skip the most recent month)
DECILE = 0.10
MIN_STOCKS = 50
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION_START + 1:
            return {}
        window = prices.iloc[-(FORMATION_START + 1):-FORMATION_END]
        valid = window.notna().all() & (window > 0).all()
        start = window.iloc[0]
        end = window.iloc[-1]

        signal: dict[str, float] = {}
        for ticker in prices.columns[valid.to_numpy()]:
            value = float(end[ticker]) / float(start[ticker]) - 1.0
            if np.isfinite(value):
                signal[str(ticker)] = value

        n = len(signal)
        if n < MIN_STOCKS:
            return {}
        k = max(1, int(math.floor(n * DECILE)))

        items = list(signal.items())
        winners = [t for t, _ in sorted(items, key=lambda kv: (-kv[1], kv[0]))[:k]]
        losers = [t for t, _ in sorted(items, key=lambda kv: (kv[1], kv[0]))[:k]]

        out: dict[str, float] = {}
        for t in winners:
            out[t] = LEG_WEIGHT / k
        for t in losers:
            out[t] = -LEG_WEIGHT / k
        return out
