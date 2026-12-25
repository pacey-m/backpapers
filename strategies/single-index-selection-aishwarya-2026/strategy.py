"""Single Index Model stock selection with a cash exit.

Paper: Aishwarya A M and Manoj Kumara N V. (2026), "Risk-Return Analysis for
Constructing an Optimal Portfolio of Indian FMCG Stocks: An Application of
Sharpe's Single Index Model", Zenodo. doi:10.5281/zenodo.25559881

Rules (meta.json "rules"):
1. On the last session of each month, take the adjusted closes at the last 13
   month-ends (including the current one) and compute 12 simple monthly returns
   for every current S&P 500 member and for SPY. A stock is eligible only if it
   has all 13 month-end closes.
2. Set the monthly risk-free rate Rf to the latest available ^IRX close on or
   before the decision date, divided by 100 and then by 12.
3. For each eligible stock compute: R = mean of its 12 monthly returns; beta =
   sample covariance with SPY's monthly returns divided by the sample variance of
   SPY's returns (Vm); alpha = R minus beta times SPY's mean monthly return; s2 =
   sample variance (divisor n-1) of the 12 residuals (stock return minus alpha
   minus beta times SPY return).
4. Keep only stocks with beta > 0 and s2 > 0. Rank them from highest to lowest
   excess return-to-beta ratio, (R - Rf) / beta.
5. Going down the ranking, compute for each position i:
   C_i = Vm * sum_{j<=i}[(R_j - Rf) * beta_j / s2_j]
         / (1 + Vm * sum_{j<=i}[beta_j^2 / s2_j]).
6. The cut-off C* is the C_i of the last stock in the ranking whose ratio
   (R - Rf) / beta is greater than its own C_i. The selected stocks are those
   from the top of the ranking down to that stock.
7. For each selected stock compute Z = (beta / s2) * ((R - Rf) / beta - C*), set
   negative values to zero, and set its weight to Z divided by the sum of all Z.
   Total long exposure is 100%, with no short positions, no leverage and no cap
   per stock.
8. If no stock has a return above Rf, so that none clears the cut-off, hold 100%
   cash. With several hundred candidates this is expected to be rare.
9. SPY and ^IRX always have weight 0. Positions are held until the next
   month-end decision.

Implementation notes
* A month-end close is the close on the last row of each calendar month in the
  window. Nothing is forward-filled: a stock missing any of the 13 closes is not
  eligible. The engine's one forced initial decision is not a month-end; there
  the latest close stands in for the current month-end close.
* Ties in the ranking are broken by ticker name.
* Cash is held if there are fewer than 13 month-ends, SPY lacks one of them or
  has zero variance, ^IRX has no value, or no stock qualifies.
* lookback = 290 sessions always contains the 13 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RISK_FREE = "^IRX"
RETURN_MONTHS = 12


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "^IRX"]
    rebalance = "M"
    lookback = 290

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[last_of_month].iloc[-(RETURN_MONTHS + 1):]
        if len(month_end) < RETURN_MONTHS + 1:
            return {}

        irx = prices[RISK_FREE].dropna()
        market_close = month_end[MARKET].to_numpy(dtype=float)
        if irx.empty or np.isnan(market_close).any():
            return {}
        rf = float(irx.iloc[-1]) / 100.0 / 12.0

        market = market_close[1:] / market_close[:-1] - 1.0
        market_dev = market - market.mean()
        vm = float((market_dev ** 2).sum()) / (RETURN_MONTHS - 1)
        if vm <= 0.0:
            return {}

        stocks = sorted(t for t in prices.columns if t not in (MARKET, RISK_FREE))
        closes = month_end[stocks].dropna(axis=1)
        if closes.shape[1] == 0:
            return {}
        values = closes.to_numpy(dtype=float)
        returns = values[1:] / values[:-1] - 1.0

        mean = returns.mean(axis=0)
        cov = ((returns - mean) * market_dev[:, None]).sum(axis=0) / (RETURN_MONTHS - 1)
        beta = cov / vm
        alpha = mean - beta * market.mean()
        residuals = returns - alpha - beta * market[:, None]
        s2 = residuals.var(axis=0, ddof=1)

        keep = (beta > 0.0) & (s2 > 0.0)
        if not keep.any():
            return {}
        names = closes.columns.to_numpy()[keep]
        beta, s2 = beta[keep], s2[keep]
        excess = mean[keep] - rf
        ratio = excess / beta

        # Stable sort on alphabetically ordered names: ties go by ticker.
        order = np.argsort(-ratio, kind="stable")
        names, beta, s2 = names[order], beta[order], s2[order]
        excess, ratio = excess[order], ratio[order]

        cut = vm * np.cumsum(excess * beta / s2) / (1.0 + vm * np.cumsum(beta ** 2 / s2))
        qualifying = np.flatnonzero(ratio > cut)
        if qualifying.size == 0:
            return {}
        last = int(qualifying[-1])
        cut_off = cut[last]

        selected = slice(0, last + 1)
        z = np.maximum((beta[selected] / s2[selected]) * (ratio[selected] - cut_off), 0.0)
        total = float(z.sum())
        if total <= 0.0:
            return {}
        return {str(t): float(v / total) for t, v in zip(names[selected], z) if v > 0.0}
