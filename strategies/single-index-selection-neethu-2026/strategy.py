"""Single Index Model stock selection (excess return to beta).

Paper: Neethu M and Manoj Kumara N V. (2026), "Risk-Return Analysis for
Constructing an Optimal Portfolio of Indian IT and Telecommunication Stocks: An
Application of Sharpe's Single Index Model", Zenodo. doi:10.5281/zenodo.25557982

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. Take the last 13 month-end
   adjusted closes (including the decision date) and compute 12 simple monthly
   returns for each current S&P 500 member, for SPY (the market) and for BIL
   (the risk-free asset). Only members with all 13 month-end closes are eligible.
2. The monthly risk-free rate Rf is the arithmetic mean of BIL's 12 monthly
   returns.
3. For each eligible stock compute the mean monthly return Ri, beta = sample
   covariance with SPY divided by the sample variance of SPY (ddof=1),
   alpha = Ri - beta x mean SPY return, and the unsystematic variance s2 =
   sample variance (ddof=1) of the residuals ri - alpha - beta x rm.
4. Keep only stocks with beta > 0, Ri > Rf and s2 > 0.
5. Rank the remaining stocks by (Ri - Rf) / beta, highest first.
6. Going down the ranking, compute for each position k:
   Ck = Vm x sum_{j<=k} [(Rj - Rf) x betaj / s2j]
        / (1 + Vm x sum_{j<=k} [betaj^2 / s2j]),
   where Vm is the sample variance of SPY's 12 monthly returns (ddof=1).
7. The cut-off C* is the Ck of the last ranked stock whose (Rk - Rf) / betak is
   greater than Ck. Select the stocks whose ratio is greater than C*.
8. For each selected stock compute Zi = (betai / s2i) x ((Ri - Rf) / betai - C*),
   and set its weight to Zi divided by the sum of all Z. The portfolio is then
   100% invested in the selected stocks, long only, with no per-stock cap.
9. If no stock qualifies, hold 100% in BIL.
10. SPY is used only in the calculations and always has weight 0 (if SPY also
    appears among the eligible columns it is not treated as a stock). Stocks not
    selected have weight 0.

Implementation notes
* Month-end closes are the last available close in each calendar month of the
  window. Nothing is filled across months: a stock with a missing month among
  its 13 month-ends is dropped. (On the engine's forced initial decision, which
  is not a month-end, the latest close stands in for the current month-end.)
* SPY and BIL are never stock candidates. If either lacks 13 month-end closes,
  or SPY's variance is zero, all weights are zero.
* Ties in the ranking are broken by ticker name.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS = 13
MARKET = "SPY"
RISK_FREE = "BIL"


class Strategy(BaseStrategy):
    universe = ["SP500", "BIL", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or RISK_FREE not in prices.columns:
            return {}
        month_end = prices.groupby(prices.index.to_period("M")).last().iloc[-MONTH_ENDS:]
        if len(month_end) < MONTH_ENDS:
            return {}
        if month_end[[MARKET, RISK_FREE]].isna().any().any():
            return {}

        complete = month_end.columns[month_end.notna().all(axis=0)]
        returns = (month_end[complete] / month_end[complete].shift(1) - 1.0).iloc[1:]

        rm = returns[MARKET].to_numpy(dtype=float)
        rm_dev = rm - rm.mean()
        market_var = float((rm_dev ** 2).sum()) / (len(rm) - 1)
        if not market_var > 0.0:
            return {}
        risk_free = float(returns[RISK_FREE].mean())

        # Sorted by ticker so that the stable ranking below breaks ties by name.
        stocks = sorted(t for t in complete if t not in (MARKET, RISK_FREE))
        if not stocks:
            return {RISK_FREE: 1.0}
        y = returns[stocks].to_numpy(dtype=float)
        mean = y.mean(axis=0)
        beta = rm_dev @ (y - mean) / (len(rm) - 1) / market_var
        alpha = mean - beta * rm.mean()
        residuals = y - alpha - np.outer(rm, beta)
        s2 = residuals.var(axis=0, ddof=1)

        keep = (beta > 0.0) & (mean > risk_free) & (s2 > 0.0)
        if not keep.any():
            return {RISK_FREE: 1.0}
        names = np.array(stocks, dtype=object)[keep]
        beta = beta[keep]
        s2 = s2[keep]
        excess = mean[keep] - risk_free
        ratio = excess / beta

        order = np.argsort(-ratio, kind="stable")
        names, beta, s2 = names[order], beta[order], s2[order]
        excess, ratio = excess[order], ratio[order]

        numerator = market_var * np.cumsum(excess * beta / s2)
        denominator = 1.0 + market_var * np.cumsum(beta ** 2 / s2)
        c_k = numerator / denominator
        above = np.flatnonzero(ratio > c_k)
        if above.size == 0:
            return {RISK_FREE: 1.0}
        cutoff = c_k[above[-1]]

        selected = ratio > cutoff
        z = (beta[selected] / s2[selected]) * (ratio[selected] - cutoff)
        total = float(z.sum())
        if not (np.isfinite(total) and total > 0.0):
            return {RISK_FREE: 1.0}
        return {str(t): float(v / total) for t, v in zip(names[selected], z)}
