"""Crypto cross-sectional low-volatility long-short.

Paper: Liu, C. (2026), "What Funding Does to Crypto Factor Returns: Evidence
from Perpetual Futures", SSRN working paper. doi:10.2139/ssrn.7736138

Rules (meta.json "rules"):
1. Universe: the 17 crypto pairs listed in instruments, on the 24/7 daily UTC
   calendar. A coin is eligible on a decision date only if it has at least 31
   valid daily closes up to and including that date.
2. Rebalance weekly on the last session of each week.
3. On each rebalance date, compute each eligible coin's volatility as the
   standard deviation of its last 30 daily simple returns. The returns come
   from the last 31 daily closes, ending on the decision date.
4. Rank the eligible coins by volatility. Let n be the number of eligible
   coins and k = floor(n/3), with k at least 1.
5. Long leg: the k coins with the lowest volatility, each with weight +0.5/k.
6. Short leg: the k coins with the highest volatility, each with weight -0.5/k.
7. All other coins get weight 0. Gross exposure is 1.0 and net exposure is 0.
   No cash yield is assumed.
8. If fewer than 3 coins are eligible, hold no positions.

Implementation notes
* Crypto calendar: every UTC day is a session; "W" decides on Sundays (the
  engine's last session of the week). The engine's forced first decision may
  fall on another weekday; the same rules are applied there.
* Eligibility: the last 31 closes in the window must all be finite and
  positive (a coin with any NaN close in that 31-day window is dropped).
* Volatility is the sample standard deviation (ddof=1, the pandas default)
  of the 30 daily simple returns.
* Ties in volatility are broken by the order of tickers in ``universe``
  (earlier ticker ranks first in both the low and the high sort).
* With n >= 3, k = floor(n/3) >= 1 and 2k <= n, so the legs never overlap.
* When fewer than 3 coins are eligible, every ticker gets weight 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_CLOSES = 31          # 31 closes -> 30 daily returns
MIN_ELIGIBLE = 3
LEG_GROSS = 0.5

UNIVERSE = [
    "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
    "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
    "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
]


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "W"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < N_CLOSES:
            return out

        window = prices.iloc[-N_CLOSES:]
        vols: list[tuple[float, int, str]] = []
        for i, t in enumerate(self.universe):
            if t not in window.columns:
                continue
            closes = window[t].to_numpy(dtype=float)
            if not np.all(np.isfinite(closes)) or np.any(closes <= 0.0):
                continue
            rets = closes[1:] / closes[:-1] - 1.0
            vol = float(np.std(rets, ddof=1))
            if not math.isfinite(vol):
                continue
            vols.append((vol, i, t))

        n = len(vols)
        if n < MIN_ELIGIBLE:
            return out
        k = max(n // 3, 1)

        low = sorted(vols, key=lambda x: (x[0], x[1]))[:k]
        high = sorted(vols, key=lambda x: (-x[0], x[1]))[:k]
        for _, _, t in low:
            out[t] = LEG_GROSS / k
        for _, _, t in high:
            out[t] = -LEG_GROSS / k
        return out
