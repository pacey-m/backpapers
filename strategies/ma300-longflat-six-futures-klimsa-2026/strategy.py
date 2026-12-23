"""300-day trend rule on six futures markets (long-flat, inverse-volatility weights).

Paper: Klimsa, J. (2026), "Buying the Dip versus Holding and Trend Following:
Evidence from the S&P 500, 1999-2026", SSRN working paper.
doi:10.2139/ssrn.7813878

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, 6E=F, ZC=F. Decisions are made at each
   daily close (rebalance D); trades execute at the next session's close.
2. Signal per market: compute the 300-session simple moving average of the
   back-adjusted close (the current close and the 299 before it). Because
   prices are back-adjusted, use only this comparison and not price levels for
   anything else. The market is 'on' if the close is above the average,
   otherwise 'off'.
3. Risk estimate: for each market compute the standard deviation of daily
   simple returns over the last 60 sessions.
4. Weights: base weight_i = (1/vol_i) / sum over all six markets of (1/vol_j),
   so the six base weights always sum to 1. An 'on' market gets +weight_i. An
   'off' market gets 0. There are no short positions.
5. Gross exposure is therefore at most 100% of NAV. Slices of markets that are
   off stay in cash, which earns nothing.
6. No decision is made until at least 300 sessions of history are available
   for every market. Use the warm-up before 2018 for this.
7. Expected to be out of each individual market roughly 35-45% of the time, so
   the portfolio is rarely fully invested.

Implementation notes
* lookback = 300 sessions: exactly the 300 closes the moving average needs; the
  last 61 of them give the 60 daily simple returns for the volatility.
* Weights are recomputed and sent at every daily decision, with no trading
  threshold (per the extraction notes).
* Rule 6: if fewer than 300 priced sessions are available for any market, the
  strategy holds nothing (all weights 0). The extraction notes mention 301;
  the rules say 300, and the rules govern.
* The standard deviation is the sample standard deviation (pandas default,
  ddof=1). If any market's volatility is zero or not finite, the inverse-vol
  normalisation over all six is undefined, so the strategy holds nothing that day.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_SESSIONS = 300
VOL_SESSIONS = 60


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F", "ZC=F"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        window = prices[self.universe].iloc[-SMA_SESSIONS:]
        if len(window) < SMA_SESSIONS or window.isna().any().any():
            return flat

        sma = window.mean()
        close = window.iloc[-1]
        returns = window.iloc[-(VOL_SESSIONS + 1):].pct_change().iloc[1:]
        vol = returns.std()

        inv_vol = {}
        for t in self.universe:
            v = float(vol[t])
            if not math.isfinite(v) or v <= 0.0:
                return flat
            inv_vol[t] = 1.0 / v
        total = sum(inv_vol.values())

        return {
            t: (inv_vol[t] / total if float(close[t]) > float(sma[t]) else 0.0)
            for t in self.universe
        }
