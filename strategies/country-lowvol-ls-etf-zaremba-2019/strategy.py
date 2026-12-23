"""Country low-volatility long-short on country ETFs.

Paper: Zaremba, A. (2019), "The Cross Section of Country Equity Returns: A
Review of Empirical Literature", Journal of Risk and Financial Management
12(4), 165. doi:10.3390/jrfm12040165

Rules (meta.json "rules"):
1. Universe: the 25 country ETFs listed in instruments. At each month-end, an
   ETF is eligible only if it has at least 253 sessions of history.
2. Signal: for each eligible ETF, compute the standard deviation of its daily
   adjusted-close returns over the last 252 sessions.
3. Rank the eligible ETFs by this volatility. The bottom third (lowest
   volatility) is the long leg and the top third (highest volatility) is the
   short leg. Use floor(N/3) names per leg, with at least 3.
4. Weights: each long name gets +1/k and each short name gets -1/k, where k is
   the number of names per leg. Gross exposure is 2 and net exposure is 0.
   Names in neither leg get weight 0.
5. Rebalance on the last session of each month. Trades execute at the next
   session's close (handled by the engine).

Implementation notes
* Eligibility: an ETF is eligible if its last 253 closes in the window are all
  priced (no NaN). This gives the 252 daily returns of the signal.
* "floor(N/3) names per leg, with at least 3" is read as a requirement: k =
  floor(N/3) must be at least 3, so at least 9 eligible ETFs are needed. If
  fewer are eligible, the month is skipped and the portfolio is flat (all
  weights 0). In practice the engine starts the backtest only once every ETF
  has a full lookback, so N is 25 and k is 8.
* Volatility is the sample standard deviation (ddof=1) of simple daily
  returns; the scaling does not affect the ranking. Ties are broken by ticker.
* The engine's forced initial decision is not a month-end; the same rule is
  applied on that date with the latest close.
* All 25 tickers are returned, with 0.0 for names not held.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252          # daily returns in the volatility window
MIN_HISTORY = VOL_WINDOW + 1  # sessions of prices needed for eligibility
MIN_PER_LEG = 3


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWQ", "EWP", "EWI",
        "EWL", "EWD", "EWN", "EWK", "EWO", "EWY", "EWT", "EWZ", "EWW", "EZA",
        "FXI", "THD", "TUR", "EPOL", "INDA",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MIN_HISTORY:
            return out

        window = prices[self.universe].iloc[-MIN_HISTORY:]
        eligible = [t for t in self.universe if bool(window[t].notna().all())]
        if not eligible:
            return out

        returns = window[eligible].pct_change().iloc[1:]
        vol = returns.std(ddof=1)
        vols = [(float(vol[t]), t) for t in eligible if math.isfinite(float(vol[t]))]

        n = len(vols)
        k = n // 3
        if k < MIN_PER_LEG:
            return out

        ranked = sorted(vols)  # ascending volatility, ties broken by ticker
        longs = [t for _, t in ranked[:k]]
        shorts = [t for _, t in ranked[-k:]]
        for t in longs:
            out[t] = 1.0 / k
        for t in shorts:
            out[t] = -1.0 / k
        return out
