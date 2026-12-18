"""Diversified futures trend following (CTA core strategy).

Paper: Hutchinson, M. C. and O'Brien, J. J. (2014), "Is This Time Different?
Trend-Following and Financial Crises", The Journal of Alternative Investments
17(2), 82-107. doi:10.3905/jai.2014.17.2.082

Rules (meta.json "rules"):
1. At each month-end, for each of the 20 futures compute the total return over
   the past 252 sessions from the back-adjusted close prices (ratio of today's
   close to the close 252 sessions earlier, minus 1).
2. Signal is +1 if that return is positive, -1 if negative.
3. Estimate each future's annualised volatility as the standard deviation of
   daily returns over the past 60 sessions times sqrt(252).
4. Raw weight = signal * (10% / volatility) / N, with N = 20, so each market
   targets 10% annualised volatility contribution before diversification.
5. If the sum of absolute weights exceeds 2, scale all weights proportionally
   so it equals 2.
6. Hold the weights until the next month-end; skip any market lacking
   sufficient history.

Implementation notes
* The 252-session return uses the last close and the close 252 rows earlier,
  so a market needs 253 priced rows; with fewer it gets weight 0. N stays 20
  whatever the number of active markets.
* Volatility is the sample standard deviation (pandas default, ddof=1) of the
  last 60 daily simple returns (61 closes), times sqrt(252).
* A return of exactly zero, or a zero/undefined volatility, gives weight 0
  (simplest reading: no signal).
* Weights are signed notional fractions of NAV on the back-adjusted continuous
  series; returns are computed only from ratios of the same ticker's prices.
* The engine's forced first decision is not a month-end; the latest close is
  used there as for any decision.
* lookback = 300 sessions covers the 253 rows needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 252
VOL_WINDOW = 60
TARGET_VOL = 0.10
N_MARKETS = 20
MAX_GROSS = 2.0
ANNUAL = 252.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "ZF=F", "CL=F", "NG=F", "GC=F",
        "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "6E=F", "6J=F", "6B=F",
        "6A=F", "6C=F", "KT=F", "YO=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in self.universe:
            if t not in prices.columns:
                continue
            px = prices[t].dropna()
            if len(px) < MOM_WINDOW + 1:
                continue
            now = float(px.iloc[-1])
            past = float(px.iloc[-1 - MOM_WINDOW])
            if not (math.isfinite(now) and math.isfinite(past)) or past <= 0.0:
                continue
            ret = now / past - 1.0
            if ret > 0.0:
                signal = 1.0
            elif ret < 0.0:
                signal = -1.0
            else:
                continue
            daily = px.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
            vol = float(daily.std()) * math.sqrt(ANNUAL)
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            out[t] = signal * (TARGET_VOL / vol) / N_MARKETS

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: w * scale for t, w in out.items()}
        return {t: float(w) for t, w in out.items()}
