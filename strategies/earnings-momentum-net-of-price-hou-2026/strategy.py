"""Earnings momentum net of price momentum.

Paper: Hou, K., Loh, R. K., Peng, L. and Xiong, W. (2026), "A Tale of Two
Anomalies: The Implications of Investor Attention for Price and Earnings
Momentum", Management Science. doi:10.1287/mnsc.2025.00836

Rules (meta.json "rules"):
1. On the last session of each month, start from the S&P 500 members on that
   date and drop real estate investment trusts (SIC code 6798).
2. For each stock, compute the standardized unexpected earnings (SUE) from filed
   quarterly figures. The earnings item is income before extraordinary items; if
   it is not available for all the quarters needed, use net income for all of
   them instead. The earnings change of a quarter is its earnings minus the
   earnings of the same fiscal quarter one year earlier. SUE is the latest
   quarter's change divided by the sample standard deviation of the eight most
   recent quarterly changes, the latest included. This needs 12 consecutive
   quarters; leave the stock out if any is missing or if the standard deviation
   is zero.
3. Use a stock only if its most recent quarterly earnings were made public
   within the four months before the decision date. The filing date of that
   quarter's figures stands in for the announcement date.
4. Compute each stock's past return as the adjusted close at the month-end one
   month before the decision month-end, divided by the adjusted close at the
   month-end twelve months before it, minus 1.
5. Across all stocks that have both values, run one ordinary least squares
   regression with an intercept of SUE on the past return, and take each stock's
   residual as its signal.
6. Sort the stocks into five equal-sized groups by the residual. Buy the group
   with the highest residuals and short the group with the lowest residuals.
7. Weight stocks equally within each side, with the long side totalling +100% of
   NAV and the short side -100%. Hold for one month, then form the portfolio
   again. All other stocks have zero weight.

Implementation notes
* The past return runs from month-end t-12 to month-end t-1, where t is the
  decision month. A month-end close is the close on the last session of that
  calendar month in the price window; both closes must exist.
* The engine's forced first decision is not a month-end; there the decision date
  stands in for month-end t.
* Quarters are checked by period end date: neighbouring quarters must end 70 to
  125 days apart (this allows 12- to 17-week fiscal quarters), and each of the
  eight changes must compare quarters ending 365 days apart, give or take 20.
* The filing date is the one the engine reports for the latest quarter (the day
  its figures were last filed).
* Each group holds floor(n / 5) stocks from each end of the sorted residuals,
  ties broken by ticker.
* If fewer than 50 stocks are eligible, the portfolio is held in cash.
* A stock with no SIC code is not treated as a REIT.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REIT_SIC = 6798
QUARTERS = 12
CHANGES = 8
MIN_QUARTER_GAP_DAYS = 70
MAX_QUARTER_GAP_DAYS = 125
YEAR_DAYS = 365
YEAR_TOLERANCE_DAYS = 20
FRESH_MONTHS = 4
FAR_MONTHS = 12
SKIP_MONTHS = 1
GROUPS = 5
MIN_STOCKS = 50
SIDE = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        if accounts is None or len(month_end) <= FAR_MONTHS:
            return {}

        period_end = accounts.quarterly("period_end")
        if len(period_end) < QUARTERS:
            return {}
        tickers = period_end.columns

        # 12 consecutive quarters, matched by period end date.
        day = np.timedelta64(1, "D")
        dates = period_end.iloc[:QUARTERS].to_numpy()
        gaps = (dates[:-1] - dates[1:]) / day
        consecutive = ((gaps >= MIN_QUARTER_GAP_DAYS) & (gaps <= MAX_QUARTER_GAP_DAYS)).all(axis=0)
        years = (dates[:CHANGES] - dates[4:QUARTERS]) / day
        year_apart = (np.abs(years - YEAR_DAYS) <= YEAR_TOLERANCE_DAYS).all(axis=0)

        # One earnings item per stock for all 12 quarters.
        primary = accounts.quarterly("income_before_extraordinary").iloc[:QUARTERS]
        fallback = accounts.quarterly("net_income").iloc[:QUARTERS]
        earnings = np.where(primary.notna().all().to_numpy(), primary.to_numpy(), fallback.to_numpy())

        changes = earnings[:CHANGES] - earnings[4:QUARTERS]
        spread = changes.std(axis=0, ddof=1)
        sue = np.full(len(tickers), np.nan)
        np.divide(changes[0], spread, out=sue, where=spread > 0)

        cutoff = ctx.date - pd.DateOffset(months=FRESH_MONTHS)
        fresh = (accounts.quarterly("filed").iloc[0] >= cutoff).to_numpy()
        not_reit = (accounts.industry.reindex(tickers) != REIT_SIC).to_numpy()

        near = month_end.iloc[-1 - SKIP_MONTHS]
        far = month_end.iloc[-1 - FAR_MONTHS]
        past = (near / far - 1.0).reindex(tickers)

        data = pd.DataFrame({"sue": sue, "past": past.to_numpy()}, index=tickers)
        data = data[consecutive & year_apart & fresh & not_reit]
        data = data.replace([np.inf, -np.inf], np.nan).dropna()
        if len(data) < MIN_STOCKS:
            return {}

        # Cross-sectional OLS of SUE on the past return; the residual is the signal.
        x = data["past"] - data["past"].mean()
        y = data["sue"] - data["sue"].mean()
        variance = float((x ** 2).sum())
        slope = float((x * y).sum()) / variance if variance > 0.0 else 0.0
        residual = y - slope * x

        ranked = residual.sort_index().sort_values(kind="stable")
        size = len(ranked) // GROUPS
        weight = SIDE / size
        target = {ticker: -weight for ticker in ranked.index[:size]}
        target.update({ticker: weight for ticker in ranked.index[-size:]})
        return target
