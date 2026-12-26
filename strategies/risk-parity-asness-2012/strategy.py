"""Levered risk parity hedged with 60/40.

Paper: Asness, C. S., Frazzini, A. and Pedersen, L. H. (2012), "Leverage Aversion
and Risk Parity", Financial Analysts Journal 68(1). doi:10.2469/faj.v68.n1.1

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using only data up to and
   including that day.
2. For each of the 11 futures, take month-end closes (the last close of each
   calendar month, the current one included) and compute simple monthly returns.
   Use the most recent 32 monthly returns, or all available if fewer.
3. Build three asset-class return series: equities = ES=F; bonds = ZN=F;
   commodities = the equal-weighted average, month by month, of the returns of
   CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F and LE=F that are available
   that month.
4. If fewer than 24 monthly returns exist for all three series, hold nothing.
5. Estimate each asset class's volatility as the sample standard deviation of
   its monthly returns in the window, and their 3x3 sample covariance matrix
   over the same months.
6. Unlevered risk parity weights: each asset class gets a weight proportional to
   1 / its volatility, normalised so the three weights sum to 1.
7. Using the covariance matrix, compute the volatility of the unlevered risk
   parity portfolio and of the benchmark (60% equities, 40% bonds, 0%
   commodities). Leverage L = benchmark volatility / risk parity volatility,
   capped at 4.
8. Target weights (notional, fraction of NAV): ES=F = L x equity weight - 0.60;
   ZN=F = L x bond weight - 0.40; each commodity future = L x commodity weight /
   N, where N is the number of commodity futures with a price on the decision
   date (normally 9).
9. If the sum of absolute target weights exceeds 2, scale all weights down
   proportionally so that it equals 2.

Implementation notes
* The three series are aligned on the months where all of them have a return;
  volatilities and covariances use those months only.
* The decision date's close is the current month's "month-end close". (On the
  engine's forced initial decision, which is not a month-end, the latest close
  stands in for it.)
* A commodity without a price on the decision date gets weight 0 and is not
  counted in N.
* If a volatility is zero or undefined, hold nothing.
* lookback = 700 sessions (about 33 months) covers the 33 month-end closes
  needed for 32 monthly returns.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = "ES=F"
BOND = "ZN=F"
COMMODITIES = ["CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F"]
RETURN_MONTHS = 32
MIN_MONTHS = 24
BENCHMARK = [0.60, 0.40, 0.0]  # equities, bonds, commodities
MAX_LEVERAGE = 4.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [EQUITY, BOND, *COMMODITIES]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        monthly = (month_end / month_end.shift(1) - 1.0).iloc[1:].iloc[-RETURN_MONTHS:]
        series = pd.DataFrame(
            {
                "equities": monthly[EQUITY],
                "bonds": monthly[BOND],
                "commodities": monthly[COMMODITIES].mean(axis=1),
            }
        ).dropna()
        if len(series) < MIN_MONTHS:
            return {}

        cov = series.cov().to_numpy()
        vol = np.sqrt(np.diag(cov))
        if not np.all(np.isfinite(vol)) or np.any(vol <= 0.0):
            return {}

        inverse = 1.0 / vol
        parity = inverse / inverse.sum()
        benchmark = np.array(BENCHMARK)
        parity_var = float(parity @ cov @ parity)
        benchmark_var = float(benchmark @ cov @ benchmark)
        if parity_var <= 0.0:
            return {}
        leverage = min(math.sqrt(max(benchmark_var, 0.0) / parity_var), MAX_LEVERAGE)

        targets = {
            EQUITY: float(leverage * parity[0] - BENCHMARK[0]),
            BOND: float(leverage * parity[1] - BENCHMARK[1]),
        }
        close = prices.iloc[-1]
        available = [t for t in COMMODITIES if pd.notna(close[t])]
        for ticker in available:
            targets[ticker] = float(leverage * parity[2] / len(available))

        gross = sum(abs(w) for w in targets.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            targets = {t: w * scale for t, w in targets.items()}
        return targets
