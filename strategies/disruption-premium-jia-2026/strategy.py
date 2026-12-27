"""Disruption premium: short bitcoin-sensitive stocks.

Paper: Jia, B., Goodell, J. W. and Shen, D. (2026), "Identifying the Disruption
Premium: Evidencing the Role of Retail Investor Biases in the Chinese Market",
Journal of International Financial Management and Accounting.
doi:10.1111/jifm.70023

Rules (meta.json "rules"):
1. Decide on the last session of each month. The candidate stocks are the
   S&P 500 members on that date.
2. Compute simple daily returns from adjusted closes over the last 252 sessions,
   ending on the decision date, for each member and for GBTC.
3. The market return on each day is the equal-weighted average of the available
   daily returns of the current members.
4. For each stock with at least 200 valid daily returns in the window (and a
   valid close on the decision date), run an ordinary least squares regression
   with an intercept: stock return = a + b_mkt * market return + b_btc * GBTC
   return. Use only days on which both the stock and GBTC have a return.
5. Rank the eligible stocks by b_btc (the signed coefficient). Let n be one
   fifth of the number of eligible stocks, rounded down.
6. Go long the n stocks with the lowest b_btc, equally weighted, with a total
   weight of +1.0.
7. Go short the n stocks with the highest b_btc, equally weighted, with a total
   weight of -1.0.
8. All other stocks and GBTC have zero weight. Hold the positions until the next
   month-end.
9. If GBTC has fewer than 200 valid returns in the window, or fewer than 50
   stocks are eligible, hold no positions.

Implementation notes
* lookback = 253 rows gives the 252 daily returns.
* GBTC is signal-only. It is excluded from the market average and the ranking
  and never receives a weight.
* Missing prices are not forward-filled: a return needs both closes.
* Ties in b_btc are broken by ticker name.
* Each weight is shrunk by a factor of (1 - 1e-9) so that floating-point sums
  cannot push gross exposure above 2.
* The engine's one forced initial decision, before reporting starts, is not a
  month-end; the same calculation is applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "GBTC"
WINDOW = 252
MIN_OBS = 200
MIN_STOCKS = 50
QUANTILES = 5
SIDE_WEIGHT = 1.0
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500", "GBTC"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if SIGNAL not in prices.columns:
            return {}

        window = prices.iloc[-(WINDOW + 1):]
        returns = (window / window.shift(1) - 1.0).iloc[1:]
        returns = returns.where(np.isfinite(returns))

        btc = returns[SIGNAL].to_numpy(dtype=float)
        btc_valid = np.isfinite(btc)
        if int(btc_valid.sum()) < MIN_OBS:
            return {}

        members = [t for t in prices.columns if t != SIGNAL]
        stock_returns = returns[members]
        market = stock_returns.mean(axis=1).to_numpy(dtype=float)
        values = stock_returns.to_numpy(dtype=float)
        valid = np.isfinite(values)
        has_close = window[members].iloc[-1].notna().to_numpy()
        eligible = has_close & (valid.sum(axis=0) >= MIN_OBS)
        if int(eligible.sum()) < MIN_STOCKS:
            return {}

        design = np.column_stack([np.ones(len(btc)), market, btc])
        betas: list[tuple[float, str]] = []
        for j in np.flatnonzero(eligible):
            days = valid[:, j] & btc_valid
            coef = np.linalg.lstsq(design[days], values[days, j], rcond=None)[0]
            betas.append((float(coef[2]), members[j]))

        ranked = [ticker for _, ticker in sorted(betas)]
        n = len(ranked) // QUANTILES
        weight = SIDE_WEIGHT / n * ROUNDING_GUARD

        targets = {ticker: weight for ticker in ranked[:n]}
        targets.update({ticker: -weight for ticker in ranked[-n:]})
        return targets
