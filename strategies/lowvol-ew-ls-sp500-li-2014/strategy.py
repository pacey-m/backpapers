"""Equal-weighted low-volatility minus high-volatility long-short (S&P 500).

Paper: Li, X., Sullivan, R. N. and Garcia-Feijoo, L. (2014), "The Limits to
Arbitrage and the Low-Volatility Anomaly", Financial Analysts Journal 70(1).
doi:10.2469/faj.v70.n1.3

Rules (meta.json "rules"):
1. At each month-end decision date, take the S&P 500 members on that date that
   have a full 252-session history of adjusted closes.
2. For each stock compute the standard deviation of its daily simple returns
   over the last 252 sessions (about 12 months).
3. Rank stocks by this volatility. The lowest-volatility 20% form the long leg
   and the highest-volatility 20% form the short leg.
4. Weight each stock in the long leg at +0.5/N_long and each stock in the short
   leg at -0.5/N_short, so gross exposure is 1.0 and the portfolio is
   dollar-neutral. Equal weights.
5. Hold until the next month-end, then recompute. All other stocks get weight 0.

Implementation notes
* 252 daily returns need 253 closes, so a stock qualifies only if all of its
  last 253 closes are present (simplest reading of "full 252-session history"
  combined with rule 2). Stocks with any missing close in that window, or a
  non-finite volatility, are dropped.
* Volatility is the sample standard deviation (ddof=1, the pandas default).
* Each leg has k = max(1, floor(0.2 * n)) stocks, n = number of qualifying
  stocks. Ties in volatility are broken by ticker (alphabetical) for
  determinism. With fewer than 2 qualifying stocks the portfolio is flat.
* The engine's forced first decision is not a month-end; the same ranking is
  applied there using the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252
QUINTILE = 0.20
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < VOL_WINDOW + 1:
            return {}
        window = prices.iloc[-(VOL_WINDOW + 1):]
        complete = window.columns[window.notna().all()]
        rets = window[complete].pct_change().iloc[1:]
        vol = rets.std()
        vol = vol[np.isfinite(vol.to_numpy(dtype=float))]

        n = len(vol)
        if n < 2:
            return {}
        k = max(1, int(math.floor(n * QUINTILE)))

        ranked = pd.DataFrame(
            {"vol": vol.to_numpy(dtype=float), "ticker": [str(t) for t in vol.index]}
        ).sort_values(["vol", "ticker"], kind="mergesort")
        tickers = list(ranked["ticker"])
        longs = tickers[:k]
        shorts = tickers[-k:]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_GROSS / len(longs)
        for t in shorts:
            out[t] = -LEG_GROSS / len(shorts)
        return out
