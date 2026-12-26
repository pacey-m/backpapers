"""Trend-filtered risk parity on global futures.

Paper: Guilleminot, B., Ohana, J.-J. and Ohana, S. (2014), "Risk- versus
Trend-Driven Global Tactical Asset Allocation", The Journal of Portfolio
Management 40(3). doi:10.3905/jpm.2014.40.3.021

Rules (meta.json "rules"):
1. Trade monthly, deciding on the last session of each month. There are four
   asset classes: equities (ES=F, NQ=F, RTY=F), bonds (ZF=F, ZN=F, ZB=F),
   commodities (CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F) and currencies
   (6E=F, 6J=F, 6B=F, 6A=F, 6C=F, 6S=F).
2. A market is eligible if it has at least 253 closes up to the decision date.
3. For each eligible market, volatility is the standard deviation of its last 60
   daily simple returns, times the square root of 252.
4. Each asset class with at least one eligible market gets an equal risk budget
   (1/4 when all four are present), split equally among its eligible markets.
   The raw weight of a market is its risk budget divided by its volatility.
5. Estimate the annualised covariance matrix of the eligible markets from the
   same last 60 daily returns. Multiply all raw weights by one common factor so
   that the estimated annualised volatility of the raw-weight portfolio equals
   8%.
6. If the sum of absolute weights then exceeds 2, scale all weights down
   proportionally so that it equals 2. These are the risk-driven weights.
7. Trend filter: for each market, compute the return over the last 252 sessions
   (latest close divided by the close 252 sessions earlier, minus 1). If it is
   greater than 0, keep the market's risk-driven weight; otherwise set its
   weight to 0.
8. Do not rescale or redistribute the removed weight, so total exposure and risk
   fall when many markets are trending down. No market is ever held short. Each
   individual market is expected to be out of the portfolio roughly 40% of the
   time.

Implementation notes
* Missing closes are forward-filled before counting closes and computing returns.
* A market with missing or zero volatility is treated as not eligible.
* The volatility scaling and the gross cap use all eligible markets, before the
  trend filter. Every market not selected gets weight 0. If no market is
  eligible, nothing is held.
* The last sentence of rule 8 describes an expected outcome; it is not enforced.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied to the latest close there.
* lookback = 260 sessions covers the 253 closes that rules 2 and 7 need.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSET_CLASSES = {
    "equities": ["ES=F", "NQ=F", "RTY=F"],
    "bonds": ["ZF=F", "ZN=F", "ZB=F"],
    "commodities": ["CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F"],
    "currencies": ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F"],
}
MIN_CLOSES = 253
VOL_WINDOW = 60
TREND_WINDOW = 252
ANNUALISATION = 252.0
TARGET_VOL = 0.08
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F",
        "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        closes = prices[self.universe].ffill()
        counts = closes.notna().sum()
        recent = closes.iloc[-(VOL_WINDOW + 1):]
        daily = (recent / recent.shift(1) - 1.0).iloc[1:]
        vol = daily.std(ddof=1) * math.sqrt(ANNUALISATION)

        eligible = [
            t for t in self.universe
            if counts[t] >= MIN_CLOSES and np.isfinite(vol[t]) and vol[t] > 0.0
        ]
        if not eligible:
            return target

        members = {
            name: [t for t in tickers if t in eligible]
            for name, tickers in ASSET_CLASSES.items()
        }
        members = {name: tickers for name, tickers in members.items() if tickers}
        class_budget = 1.0 / len(members)

        raw = pd.Series(0.0, index=eligible)
        for tickers in members.values():
            for t in tickers:
                raw[t] = class_budget / len(tickers) / vol[t]

        cov = daily[eligible].cov().to_numpy() * ANNUALISATION
        w = raw.to_numpy()
        variance = float(w @ cov @ w)
        if not math.isfinite(variance) or variance <= 0.0:
            return target
        risk_weights = raw * (TARGET_VOL / math.sqrt(variance))

        gross = float(risk_weights.abs().sum())
        if gross > MAX_GROSS:
            risk_weights = risk_weights * (MAX_GROSS / gross)

        trend = closes.iloc[-1] / closes.iloc[-(TREND_WINDOW + 1)] - 1.0
        for t in eligible:
            if trend[t] > 0.0:
                target[t] = float(risk_weights[t])
        return target
