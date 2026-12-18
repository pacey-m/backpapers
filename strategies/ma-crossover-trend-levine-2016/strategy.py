"""Volatility-scaled moving-average crossover trend on futures.

Paper: Levine, A. and Pedersen, L. H. (2016), "Which Trend Is Your Friend?",
Financial Analysts Journal 72(3). doi:10.2469/faj.v72.n3.3

Rules (meta.json "rules"):
1. For each futures market, build a synthetic price index from daily returns of
   the back-adjusted series: P_t = cumulative product of (1 + daily return),
   starting at 1.
2. Each Friday (last session of the week), compute the 16-session simple moving
   average (short) and the 64-session simple moving average (long) of P,
   including the current day.
3. Compute daily return volatility as the standard deviation of daily returns
   over the last 60 sessions.
4. Signal s = (MA16 - MA64) / (P * daily_vol * sqrt(64)), clipped to [-1, 1]
   (continuous, vol-normalised crossover). If a market has insufficient history
   or zero vol, its signal is 0.
5. Raw weight_i = s_i * (0.10 / (daily_vol_i * sqrt(260))) / N, where N is the
   number of markets with data; this targets about 10% annualised vol per
   market, diversified across N markets.
6. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so it equals 2. Capital not allocated is uninvested.
7. Positions are long when the short average is above the long average and
   short when below; held until the next weekly rebalance.

Implementation notes
* rebalance = "W": the engine calls weights on the last session of each week
  (the "Friday" of the rules, or Thursday in a holiday week). The engine's one
  forced initial decision is not a week-end; the same rule is applied there.
* The synthetic index P starts at 1 at the first priced row of the window and
  compounds the back-adjusted daily returns. The crossover signal is a ratio of
  P levels, so the starting point does not matter.
* "Sufficient history" = at least 64 priced sessions in the window (enough for
  MA64 and for 60 daily returns). N counts the markets meeting that, including
  any whose vol is zero (their signal is 0).
* daily_vol is the sample standard deviation (ddof=1) of the last 60 daily
  returns. Annualisation uses sqrt(260) exactly as the rule states, although
  futures sessions are NYSE sessions (about 252 a year).
* lookback = 100 sessions, comfortably more than the 64 needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_MA = 16
LONG_MA = 64
VOL_WINDOW = 60
VOL_TARGET = 0.10
ANNUAL_DAYS = 260
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "RTY=F", "ZN=F", "ZB=F", "ZF=F", "CL=F", "NG=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "6E=F", "6J=F",
        "6B=F", "6A=F", "6C=F", "LE=F", "KT=F", "CJ=F",
    ]
    rebalance = "W"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signals: dict[str, float] = {}
        vols: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            series = prices[t].dropna()
            if len(series) < LONG_MA:
                continue  # insufficient history: not counted in N
            rets = series.pct_change().iloc[1:]
            index = (1.0 + rets).cumprod()
            index = pd.concat([pd.Series([1.0], index=series.index[:1]), index])
            ma_short = float(index.iloc[-SHORT_MA:].mean())
            ma_long = float(index.iloc[-LONG_MA:].mean())
            p_now = float(index.iloc[-1])
            vol = float(rets.iloc[-VOL_WINDOW:].std())
            if not (math.isfinite(vol) and vol > 0.0 and math.isfinite(p_now) and p_now > 0.0):
                signals[t] = 0.0
                vols[t] = 0.0
                continue
            s = (ma_short - ma_long) / (p_now * vol * math.sqrt(LONG_MA))
            signals[t] = float(np.clip(s, -1.0, 1.0)) if math.isfinite(s) else 0.0
            vols[t] = vol

        n = len(signals)
        if n == 0:
            return {}
        raw: dict[str, float] = {}
        for t, s in signals.items():
            vol = vols[t]
            if s == 0.0 or vol <= 0.0:
                raw[t] = 0.0
            else:
                raw[t] = s * (VOL_TARGET / (vol * math.sqrt(ANNUAL_DAYS))) / n

        gross = sum(abs(w) for w in raw.values())
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0
        return {t: float(w * scale) for t, w in raw.items()}
