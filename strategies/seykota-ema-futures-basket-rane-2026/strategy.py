"""Seykota exponential average crossover on a futures basket.

Paper: Rane, S. (2026), "Legends Versus the Index: A Preregistered Backtest of
Famous Traders' Published Rules", Zenodo. doi:10.5281/zenodo.24966072

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F,
   ZW=F. Decide at each daily session close; the trade fills at the next
   session's close.
2. For each market, compute the fast exponential average with lag 15 and the
   slow one with lag 150 on the back-adjusted close. Use alpha = 2/(lag+1),
   seeded with the first close in the window (about 700 sessions).
3. A market is long when fast EMA > slow EMA. This is equivalent to entering on
   the cross above and exiting on the cross below. Otherwise its target weight
   is 0. No shorts.
4. Sizing: compute each market's annualised volatility from daily log returns
   of the last 60 sessions (std * sqrt(252)). Target weight for a long market =
   (0.15 / vol) / 12, capped at 0.5 per market. The 12 is the fixed number of
   markets in the universe, so weights do not depend on how many are long.
5. The sum of absolute weights is also capped at 2 (scale down proportionally
   if exceeded). Capital not invested stays in cash earning nothing.
6. Expected to be flat in a given market roughly 40-50% of the time. Skip a
   market if it has fewer than 160 sessions of history.

Implementation notes
* EMAs use pandas ewm(span=lag, adjust=False), i.e. alpha = 2/(lag+1) with the
  recursion seeded at the first valid close of the 700-session window.
* Volatility uses daily LOG returns as rule 4 states (the extraction notes said
  simple returns; the rules take precedence). The sample std (ddof=1) is used.
* The target weights (signal and inverse-volatility size) are recomputed and
  returned at every session close, as rule 1 reads; the rules do not say to hold
  sizes fixed between crosses, so positions are resized daily.
* A market with fewer than 160 valid closes, or a non-finite volatility, gets 0.
  A zero volatility hits the 0.5 per-market cap.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_LAG = 15
SLOW_LAG = 150
VOL_WINDOW = 60
TARGET_VOL = 0.15
N_MARKETS = 12
MAX_WEIGHT = 0.5
MAX_GROSS = 2.0
MIN_HISTORY = 160


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F",
                "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in self.universe:
            if t not in prices.columns:
                continue
            close = prices[t].dropna()
            close = close[close > 0]
            if len(close) < MIN_HISTORY:
                continue
            fast = float(close.ewm(span=FAST_LAG, adjust=False).mean().iloc[-1])
            slow = float(close.ewm(span=SLOW_LAG, adjust=False).mean().iloc[-1])
            if not (fast > slow):
                continue
            log_ret = np.log(close).diff().iloc[-VOL_WINDOW:]
            vol = float(log_ret.std()) * math.sqrt(252.0)
            if not math.isfinite(vol):
                continue
            if vol <= 0.0:
                out[t] = MAX_WEIGHT
            else:
                out[t] = float(min((TARGET_VOL / vol) / N_MARKETS, MAX_WEIGHT))

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: float(w * scale) for t, w in out.items()}
        return out
