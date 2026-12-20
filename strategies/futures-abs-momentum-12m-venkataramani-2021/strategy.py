"""Futures absolute momentum (12-month sign, equal risk).

Paper: Venkataramani, R. and Kayal, P. (2021), "Systematic investment plans vs
market-timed investments", Macroeconomics and Finance in Emerging Market
Economies. doi:10.1080/17520843.2021.1969086
(This entry applies the paper's absolute-momentum idea to CME futures.)

Rules (meta.json "rules"):
1. At each month-end decision date, for each of the 17 futures compute the
   trailing return over the last 252 sessions from the back-adjusted close
   series (close today / close 252 sessions ago - 1).
2. Signal s_i = +1 if the trailing return is positive, -1 if it is negative,
   0 if it is exactly zero or history is insufficient.
3. Estimate each market's annualised volatility as the standard deviation of
   the last 60 daily returns times sqrt(252).
4. Raw weight w_i = s_i * (0.10 / vol_i) / N, where N is the number of markets
   with a valid signal and vol_i is floored at 2%. This gives each market the
   same risk budget, with a 10% volatility target per market before dividing
   by N.
5. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so the sum is 2. Otherwise leave them unscaled; any
   remainder is cash.
6. Hold the weights until the next month-end. Trades execute at the next
   session's close.

Implementation notes
* Only returns and ratios of the back-adjusted series are used, never levels.
* A market is "valid" when it has 253 prices (for the 252-session return) and
  61 prices (for 60 daily returns) without NaN, giving a finite volatility.
  N counts the valid markets. The simplest reading is used: a valid market
  whose return is exactly zero still counts in N but gets weight 0 (this
  practically never happens). Markets without enough history get signal 0
  and do not count in N.
* Volatility uses the sample standard deviation (pandas default, ddof=1).
* lookback = 300 sessions comfortably contains the 253 rows needed. The
  engine's one forced initial decision is not a month-end; the same rule is
  applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252
VOL_SESSIONS = 60
TARGET_VOL = 0.10
VOL_FLOOR = 0.02
MAX_GROSS = 2.0
ANNUAL = 252


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "RTY=F", "ZN=F", "ZB=F", "ZF=F", "CL=F", "NG=F", "GC=F", "SI=F",
        "HG=F", "ZC=F", "ZS=F", "ZW=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signals: dict[str, float] = {}
        vols: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            p = prices[t]
            mom_window = p.iloc[-(MOM_SESSIONS + 1):]
            if len(mom_window) < MOM_SESSIONS + 1 or mom_window.isna().any():
                continue
            start, end = float(mom_window.iloc[0]), float(mom_window.iloc[-1])
            if start <= 0.0 or not math.isfinite(start) or not math.isfinite(end):
                continue
            rets = p.iloc[-(VOL_SESSIONS + 1):].pct_change().iloc[1:]
            vol = float(rets.std()) * math.sqrt(ANNUAL)
            if not math.isfinite(vol):
                continue
            trailing = end / start - 1.0
            signals[t] = 1.0 if trailing > 0 else (-1.0 if trailing < 0 else 0.0)
            vols[t] = max(vol, VOL_FLOOR)

        n = len(signals)
        out = {t: 0.0 for t in self.universe}
        if n == 0:
            return out
        for t, s in signals.items():
            out[t] = s * (TARGET_VOL / vols[t]) / n

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: w * scale for t, w in out.items()}
        return {t: float(w) for t, w in out.items()}
