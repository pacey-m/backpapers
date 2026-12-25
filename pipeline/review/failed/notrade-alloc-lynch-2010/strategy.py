"""Predictability-timed two-asset allocation with a no-trade band.

Paper: Lynch, A. W. and Tan, S. (2010), "Multiple Risky Assets, Transaction
Costs, and Return Predictability: Allocation Rules and Implications for U.S.
Investors", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109010000360

Rules (meta.json "rules"):
1. Decide on the last session of each month. Trade only IWD and IWM; ^SP500TR,
   ^GSPC and ^IRX are signals and always have weight 0.
2. Take month-end closes (the last available close in each calendar month, the
   decision date included) of IWD, IWM, ^SP500TR, ^GSPC and ^IRX from the
   available history.
3. Dividend yield at month-end m:
   x(m) = [SP500TR(m) / SP500TR(m-12)] / [GSPC(m) / GSPC(m-12)] - 1.
4. Monthly excess return of each ETF in month m+1: its month-end to month-end
   return minus ^IRX(m) / 1200 (^IRX is quoted in percent a year).
5. Using every pair (x(m), excess return in month m+1) in the history up to the
   decision date, run a separate OLS regression with intercept for IWD and for
   IWM. If there are fewer than 12 pairs, hold no position.
6. Forecast for each ETF: mu = average excess return over those pairs
   + 0.5 * slope * (x(today) - average x over those pairs).
7. Sigma is the 2x2 sample covariance matrix of the two regressions' residuals.
8. Target weights: w* = (1/4) * inverse(Sigma) * mu. Short positions and
   borrowing are allowed. If |w*_IWD| + |w*_IWM| > 2, scale both down
   proportionally so that the sum equals 2.
9. No-trade band: compare the weights last set by the rule (both 0 before the
   first trade) with the targets. If each is within 0.10 of its target, make no
   trade.
10. Otherwise, set each ETF's weight to its last-set weight clipped to the
    interval [target - 0.10, target + 0.10]. If the absolute weights then sum to
    more than 2, scale them down to 2.
11. Any capital not invested stays in cash.

Implementation notes
* Strategies must be stateless, so the "weights last set by the rule" are taken
  to be the current holdings (ctx.holdings). These include price drift since the
  last trade.
* An ETF already inside its band is returned as None (not traded), unless the
  gross cap forces both weights to be rescaled. If drift alone has pushed gross
  exposure above 2, the holdings are scaled back to 2.
* lookback = 700 sessions (about 33 month-ends, so about 20 regression pairs).
* ^IRX month-ends are forward-filled across gaps.
* The engine's forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* A missing input, a constant predictor or a singular Sigma means no change.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["IWD", "IWM"]
TOTAL_RETURN = "^SP500TR"
PRICE_INDEX = "^GSPC"
BILL = "^IRX"

YIELD_MONTHS = 12
MIN_PAIRS = 12
SHRINK = 0.5
RISK_AVERSION = 4.0
MAX_GROSS = 2.0
BAND = 0.10
SINGULAR_TOL = 1e-10


class Strategy(BaseStrategy):
    universe = ["IWD", "IWM", "^SP500TR", "^GSPC", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(
        self, prices: pd.DataFrame, ctx: Context
    ) -> dict[str, float | None] | None:
        monthly = prices.groupby(prices.index.to_period("M")).last()
        bill = monthly[BILL].ffill()

        total = monthly[TOTAL_RETURN]
        index = monthly[PRICE_INDEX]
        dividend_yield = (total / total.shift(YIELD_MONTHS)) / (
            index / index.shift(YIELD_MONTHS)
        ) - 1.0

        returns = monthly[ETFS] / monthly[ETFS].shift(1) - 1.0
        excess = returns.sub(bill.shift(1) / 1200.0, axis=0)

        # Row m+1 holds the pair (x(m), excess return in month m+1).
        pairs = excess.assign(x=dividend_yield.shift(1)).dropna()
        if len(pairs) < MIN_PAIRS:
            return {t: 0.0 for t in ETFS}

        x_today = float(dividend_yield.iloc[-1])
        if not np.isfinite(x_today) or not np.isfinite(excess.iloc[-1]).all():
            return None

        x = pairs["x"].to_numpy(dtype=float)
        y = pairs[ETFS].to_numpy(dtype=float)
        x_dev = x - x.mean()
        sxx = float(x_dev @ x_dev)
        if sxx <= 0.0:
            return None

        y_mean = y.mean(axis=0)
        slope = x_dev @ (y - y_mean) / sxx
        residuals = y - y_mean - np.outer(x_dev, slope)
        sigma = np.cov(residuals, rowvar=False, ddof=1)
        det = sigma[0, 0] * sigma[1, 1] - sigma[0, 1] * sigma[1, 0]
        if not det > SINGULAR_TOL * sigma[0, 0] * sigma[1, 1]:
            return None

        mu = y_mean + SHRINK * slope * (x_today - x.mean())
        target = np.linalg.solve(sigma, mu) / RISK_AVERSION
        if not np.isfinite(target).all():
            return None
        target_gross = float(np.abs(target).sum())
        if target_gross > MAX_GROSS:
            target = target * (MAX_GROSS / target_gross)

        held = np.array([ctx.holdings.get(t, 0.0) for t in ETFS], dtype=float)
        inside = np.abs(held - target) <= BAND
        if inside.all() and float(np.abs(held).sum()) <= MAX_GROSS:
            return None

        new = np.clip(held, target - BAND, target + BAND)
        new_gross = float(np.abs(new).sum())
        if new_gross > MAX_GROSS:
            new = new * (MAX_GROSS / new_gross)
            return {t: float(new[i]) for i, t in enumerate(ETFS)}

        return {t: None if inside[i] else float(new[i]) for i, t in enumerate(ETFS)}
