"""Low minus high technology beta.

Paper: Arfinto, E. D. (2026), "A Technology Factor in the Indonesian Cross
Section: Sector Return, Beta Compression and the Price of Technology Risk, 2010
to 2025", Prosiding Seminar Nasional Forum Manajemen Indonesia 4.
doi:10.47747/snfmi.v4i1.3843

Rules (meta.json "rules"):
1. Decide on the last session of each month. Take month-end adjusted closes (the
   last available close of each calendar month within the history window, the
   current month-end included) and compute simple monthly returns.
2. Market factor MKT: the monthly return of SPY. Technology factor TECH: the
   monthly return of XLK minus the equal-weighted average monthly return of XLB,
   XLE, XLF, XLI, XLP, XLU, XLV and XLY.
3. Estimation window: the most recent monthly returns available, up to 32 months.
4. For every S&P 500 member on the decision date that has a price on that date,
   run an OLS regression of its monthly return on a constant, MKT and TECH over
   the window, using the months where the stock has a return. Require at least
   23 monthly returns. The technology beta is the slope on TECH.
5. Rank the eligible stocks by technology beta. With N eligible stocks, each
   quintile holds floor(N/5) names; break ties by ticker in alphabetical order.
6. Hold the lowest-beta quintile long in equal weights totalling +100% of NAV,
   and the highest-beta quintile short in equal weights totalling -100% of NAV
   (gross exposure 200%).
7. All other stocks and all ETFs have zero weight. Hold until the next month-end
   rebalance. If fewer than 100 stocks are eligible, hold nothing.

Implementation notes
* A month-end close is the close on the last row of each calendar month in the
  window. Missing prices are not filled: a stock's monthly return exists only if
  both month-end prices exist. (The engine's one forced initial decision is not a
  month-end; there the latest close stands in for it.)
* lookback = 500 sessions, the most an index universe supports with its price
  history. This gives about 23 or 24 monthly returns, so the window available to
  the strategy is shorter than the 32-month cap in rule 3 and the cap does not
  bind. The 23-return minimum therefore requires a nearly complete history.
* Ties: stocks are sorted once by (beta, ticker); the long quintile is the first
  floor(N/5) names of that list and the short quintile is the last floor(N/5).
* Weights are shrunk by a factor of 1 - 1e-9 so that floating-point error cannot
  push gross exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
TECH_ETF = "XLK"
OTHER_SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLP", "XLU", "XLV", "XLY"]
ETFS = [MARKET, TECH_ETF] + OTHER_SECTORS
MAX_RETURNS = 32
MIN_RETURNS = 23
QUANTILES = 5
MIN_STOCKS = 100
LEG = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "XLK", "XLB", "XLE", "XLF", "XLI", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[last_of_month].iloc[-(MAX_RETURNS + 1):]
        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:]

        mkt = returns[MARKET]
        tech = returns[TECH_ETF] - returns[OTHER_SECTORS].mean(axis=1, skipna=False)
        design = np.column_stack([np.ones(len(returns)), mkt.to_numpy(float), tech.to_numpy(float)])
        factors_ok = np.isfinite(design).all(axis=1)

        today = prices.iloc[-1]
        stocks = [t for t in prices.columns if t not in ETFS and np.isfinite(today[t])]
        stock_returns = returns[stocks].to_numpy(float)

        betas: list[tuple[float, str]] = []
        for i, ticker in enumerate(stocks):
            y = stock_returns[:, i]
            used = factors_ok & np.isfinite(y)
            if used.sum() < MIN_RETURNS:
                continue
            coef = np.linalg.lstsq(design[used], y[used], rcond=None)[0]
            betas.append((float(coef[2]), ticker))

        if len(betas) < MIN_STOCKS:
            return {}

        ranked = [ticker for _, ticker in sorted(betas)]
        size = len(ranked) // QUANTILES
        weight = LEG / size
        target = {ticker: weight for ticker in ranked[:size]}
        target.update({ticker: -weight for ticker in ranked[-size:]})
        return target
