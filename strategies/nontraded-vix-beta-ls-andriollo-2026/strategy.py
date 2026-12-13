"""Beta-sorted long-short on a nontraded volatility factor (VIX innovations).

Paper: Andriollo, A., Robotti, C., Rossetti, G. and Zhang, X. (2026),
"Misspecification and Weak Identification in the Nontraded Factor Zoo",
SSRN Working Paper. doi:10.2139/ssrn.7686448

Rules (meta.json "rules"):
1. Rebalance on the last NYSE session of each month.
2. Daily returns: compute simple close-to-close returns for each current S&P 500
   member and for SPY. Compute the daily VIX innovation as the first difference
   of the ^VIX closing level (VIX today minus VIX on the previous session).
3. Estimation window: use the most recent 252 sessions up to and including the
   decision date.
4. Eligibility: a stock is eligible only if it has at least 200 non-missing
   daily returns in the window, with the matching SPY return and VIX change
   available on those days.
5. Beta estimate: for each eligible stock, run an OLS regression with an
   intercept of its daily return on the SPY daily return and the daily VIX
   change. The coefficient on the VIX change is the stock's VIX beta.
6. Sorting: rank eligible stocks by VIX beta and split them into quintiles.
7. Long leg: hold the lowest-beta quintile (stocks that fall most when VIX
   rises) in equal weights totalling +0.5 of NAV.
8. Short leg: hold the highest-beta quintile in equal weights totalling -0.5
   of NAV.
9. Gross exposure is 1.0 and net exposure is 0.
10. All other stocks, SPY and ^VIX get weight 0.
11. Hold the positions until the next month-end rebalance.

Implementation notes
* The 252-session window holds 252 daily returns ending at the decision date,
  so lookback = 253 prices.
* Each regression uses only the days where the stock return, the SPY return
  and the VIX change are all available.
* Quintiles: sort by VIX beta (ties broken by ticker) and take the floor(N/5)
  lowest and floor(N/5) highest stocks. With fewer than 25 eligible stocks the
  strategy holds nothing.
* SPY and ^VIX are signals only and are always returned with weight 0. The
  forced first decision (not a month-end) uses the same rules.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIN_OBS = 200
MIN_ELIGIBLE = 25
N_QUANTILES = 5
LEG_WEIGHT = 0.5
MARKET = "SPY"
VIX = "^VIX"


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "^VIX"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {MARKET: 0.0, VIX: 0.0}
        if MARKET not in prices.columns or VIX not in prices.columns:
            return out

        window = prices.iloc[-(WINDOW + 1):]
        stocks = [c for c in window.columns if c not in (MARKET, VIX)]
        stock_px = window[stocks]
        stock_ret = (stock_px / stock_px.shift(1) - 1.0).iloc[1:]
        mkt_ret = (window[MARKET] / window[MARKET].shift(1) - 1.0).iloc[1:]
        dvix = window[VIX].diff().iloc[1:]

        y_all = stock_ret.to_numpy(dtype=float)
        m = mkt_ret.to_numpy(dtype=float)
        v = dvix.to_numpy(dtype=float)
        factors_ok = np.isfinite(m) & np.isfinite(v)

        betas: list[tuple[float, str]] = []
        for j, ticker in enumerate(stocks):
            y = y_all[:, j]
            ok = factors_ok & np.isfinite(y)
            n = int(ok.sum())
            if n < MIN_OBS:
                continue
            x = np.column_stack([np.ones(n), m[ok], v[ok]])
            coef, _, rank, _ = np.linalg.lstsq(x, y[ok], rcond=None)
            if rank < 3:
                continue
            beta = float(coef[2])
            if math.isfinite(beta):
                betas.append((beta, str(ticker)))

        if len(betas) < MIN_ELIGIBLE:
            return out

        betas.sort()
        k = len(betas) // N_QUANTILES
        long_leg = [t for _, t in betas[:k]]
        short_leg = [t for _, t in betas[-k:]]
        for t in long_leg:
            out[t] = LEG_WEIGHT / k
        for t in short_leg:
            out[t] = -LEG_WEIGHT / k
        return out
