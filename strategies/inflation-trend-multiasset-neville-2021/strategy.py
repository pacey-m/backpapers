"""Multi-asset trend following as an inflation hedge.

Paper: Neville, H., Draaisma, T., Funnell, B., Harvey, C. R. and Van Hemert, O.
(2021), "The Best Strategies for Inflationary Times", The Journal of Portfolio
Management. doi:10.3905/jpm.2021.1.274

Rules (meta.json "rules"):
1. At each month-end, for each of the 17 futures, compute total returns over the
   past 21, 63 and 252 sessions from the back-adjusted prices.
2. The signal s_i is the average of the three signs (+1 if the return is above 0,
   -1 otherwise), so it takes values in {-1, -1/3, 1/3, 1}.
3. Estimate each market's annualised volatility as the standard deviation of the
   last 60 daily returns times sqrt(252).
4. Raw weight w_i = s_i * 0.10 / vol_i, capped at an absolute value of 0.5 per
   market.
5. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so it equals 2.
6. Hold the weights until the next month-end. Trades execute at the next
   session's close. There is no cash yield.

Implementation notes
* An N-session return is close[t] / close[t-N] - 1 on the back-adjusted series,
  so the 252-session return needs 253 prices. A market with fewer than 253
  priced sessions in the window gets weight 0 (extraction-step note).
* A return of exactly 0 counts as sign -1 (rule 2: "above 0" for +1).
* Volatility is the sample standard deviation (ddof=1) of the last 60 daily
  simple returns. A market with zero or non-finite volatility gets weight 0.
* The per-market cap (rule 4) is applied before the gross cap (rule 5).
* The engine's forced first decision is not a month-end; the same rule is
  applied on the latest close there.
* lookback = 300 sessions covers the 253 prices the longest signal needs.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZONS = (21, 63, 252)
VOL_WINDOW = 60
TARGET_VOL = 0.10
MAX_ABS_WEIGHT = 0.5
MAX_GROSS = 2.0
MIN_HISTORY = 253


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "ZN=F", "ZB=F", "ZF=F", "CL=F", "NG=F", "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                raw[t] = 0.0
                continue
            p = prices[t].dropna()
            if len(p) < MIN_HISTORY:
                raw[t] = 0.0
                continue
            last = float(p.iloc[-1])
            signs = []
            for n in HORIZONS:
                ret = last / float(p.iloc[-1 - n]) - 1.0
                signs.append(1.0 if ret > 0.0 else -1.0)
            signal = sum(signs) / len(signs)

            daily = p.pct_change().iloc[-VOL_WINDOW:]
            vol = float(daily.std(ddof=1)) * math.sqrt(252.0)
            if not np.isfinite(vol) or vol <= 0.0:
                raw[t] = 0.0
                continue
            w = signal * TARGET_VOL / vol
            raw[t] = float(max(-MAX_ABS_WEIGHT, min(MAX_ABS_WEIGHT, w)))

        gross = sum(abs(w) for w in raw.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            raw = {t: float(w * scale) for t, w in raw.items()}
        return raw
