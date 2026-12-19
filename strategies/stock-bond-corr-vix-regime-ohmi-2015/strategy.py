"""Stock-bond correlation and VIX regime rotation.

Paper: Ohmi, H. and Okimoto, T. (2015), "Trends in stock-bond correlations",
Applied Economics. doi:10.1080/00036846.2015.1083088
(The paper is an econometric study. This rotation rule is derived from its
findings, not taken from it; see meta.replication.)

Rules (meta.json "rules"):
1. Decide on the last session of each week; trades execute at the next
   session's close.
2. Compute the correlation of SPY and TLT daily simple returns over the last
   126 sessions (corr).
3. Compute the VIX median over the last 252 sessions and compare today's VIX
   close with it (VIX high = VIX above its median).
4. If corr < 0 and VIX is high: weight TLT = 1.0, SPY = 0 (flight-to-quality
   regime).
5. If corr < 0 and VIX is not high: weight SPY = 1.0, TLT = 0.
6. If corr >= 0: hold cash (all weights 0), since bonds no longer hedge stocks
   in this regime. The ^VIX weight is always 0.
7. Cash earns nothing. Expected to be out of the market whenever corr >= 0,
   which was a large share of 2022 to 2024.

Implementation notes
* rebalance = "W": the engine calls weights on the last session of each week
  (plus one forced initial decision), and the trade fills at the next close.
* Rows are NYSE sessions; VIX gaps are forward-filled. The 252-session median
  includes today's VIX close.
* If fewer than 252 VIX observations or 126 return pairs are available, or the
  correlation is undefined (NaN, e.g. zero variance), the portfolio is in cash.
* lookback = 260 sessions covers both the 252-session median and the 127 prices
  needed for 126 daily returns.
* ^VIX is a signal only and always gets weight 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

CORR_WINDOW = 126
VIX_WINDOW = 252


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "^VIX"]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"SPY": 0.0, "TLT": 0.0, "^VIX": 0.0}

        vix = prices["^VIX"].ffill().dropna()
        if len(vix) < VIX_WINDOW:
            return cash
        vix_window = vix.iloc[-VIX_WINDOW:]
        vix_high = float(vix_window.iloc[-1]) > float(vix_window.median())

        rets = prices[["SPY", "TLT"]].pct_change().iloc[-CORR_WINDOW:].dropna()
        if len(rets) < CORR_WINDOW:
            return cash
        corr = float(rets["SPY"].corr(rets["TLT"]))
        if math.isnan(corr) or corr >= 0.0:
            return cash

        if vix_high:
            return {"SPY": 0.0, "TLT": 1.0, "^VIX": 0.0}
        return {"SPY": 1.0, "TLT": 0.0, "^VIX": 0.0}
