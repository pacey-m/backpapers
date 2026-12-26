"""Single Index Model optimal stock portfolio with a cut-off rate.

Paper: Kanchana G A and Manoj Kumara N V. (2026), "Risk-Return Analysis for
Constructing an Optimal Portfolio of Indian Information Technology Stocks: An
Application of Sharpe's Single Index Model", Zenodo.
doi:10.5281/zenodo.25598968

Rules (meta.json "rules"):
1. At each month-end, take the month-end adjusted closes (last session of each
   month) for the latest 13 month-ends, including the decision date, and compute
   12 simple monthly price returns.
2. Eligible stocks are the S&P 500 members on the decision date that have all 13
   month-end closes. The market is SPY, over the same 12 monthly returns.
3. The monthly risk-free rate Rf is the latest available ^IRX close on or before
   the decision date, divided by 100 and then by 12.
4. For each stock, compute its mean monthly return R, its beta (sample
   covariance with SPY divided by SPY's sample variance), alpha (R minus beta
   times SPY's mean return), and the unsystematic variance s2e (sample variance,
   with divisor 11, of the residuals r - alpha - beta * r_SPY).
5. Keep only stocks with beta > 0, s2e > 0 and R > Rf. Compute the excess
   return-to-beta ratio ERB = (R - Rf) / beta and sort the stocks by ERB from
   highest to lowest.
6. Going down the sorted list, compute for each position i:
   C_i = var_m * sum_{j<=i}[(R_j - Rf) * beta_j / s2e_j]
         / (1 + var_m * sum_{j<=i}[beta_j^2 / s2e_j]),
   where var_m is the sample variance of SPY's 12 monthly returns.
7. The cut-off rate C* is the C_i of the last stock in the sorted list whose ERB
   is greater than its own C_i. Select all stocks with ERB > C*.
8. For each selected stock, compute Z = (beta / s2e) * (ERB - C*). Its weight is
   Z divided by the sum of Z over the selected stocks. The portfolio is long
   only, fully invested (weights sum to 1), with no per-stock cap.
9. Hold until the next month-end, then recompute. If no stock qualifies, hold
   cash. SPY and ^IRX always have zero weight.

Implementation notes
* A month-end close is the value on the last row of each calendar month in the
  window. A missing value there is not forward-filled: the stock is dropped.
* The engine's forced initial decision is not a month-end; there the decision
  date's close stands in for the current month-end close.
* Every column other than SPY and ^IRX is a candidate stock.
* Ties in ERB are broken by ticker.
* If SPY or ^IRX lacks the data needed, or SPY's variance is zero, hold cash.
* lookback = 280 sessions always contains at least 13 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RATE = "^IRX"
MONTH_ENDS = 13


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "^IRX"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        closes = prices.loc[is_last_of_month].iloc[-MONTH_ENDS:]
        rate = prices[RATE].dropna()
        if len(closes) < MONTH_ENDS or rate.empty or closes[MARKET].isna().any():
            return {}
        rf = float(rate.iloc[-1]) / 100.0 / 12.0

        market_close = closes[MARKET].to_numpy()
        market = market_close[1:] / market_close[:-1] - 1.0
        market_dev = market - market.mean()
        n_returns = len(market)
        var_m = float((market_dev ** 2).sum()) / (n_returns - 1)
        if var_m <= 0.0:
            return {}

        stocks = [t for t in prices.columns if t not in (MARKET, RATE)]
        stock_close = closes[stocks].dropna(axis=1)
        if stock_close.shape[1] == 0:
            return {}
        values = stock_close.to_numpy()
        returns = values[1:] / values[:-1] - 1.0
        mean = returns.mean(axis=0)
        beta = (market_dev @ (returns - mean)) / (n_returns - 1) / var_m
        alpha = mean - beta * market.mean()
        residuals = returns - alpha - np.outer(market, beta)
        s2e = residuals.var(axis=0, ddof=1)

        stats = pd.DataFrame(
            {"mean": mean, "beta": beta, "s2e": s2e}, index=stock_close.columns
        )
        stats = stats[(stats["beta"] > 0.0) & (stats["s2e"] > 0.0) & (stats["mean"] > rf)]
        if stats.empty:
            return {}
        stats = stats.assign(erb=(stats["mean"] - rf) / stats["beta"])
        stats = stats.sort_index().sort_values("erb", ascending=False, kind="stable")

        numerator = ((stats["mean"] - rf) * stats["beta"] / stats["s2e"]).cumsum()
        denominator = (stats["beta"] ** 2 / stats["s2e"]).cumsum()
        cutoffs = var_m * numerator / (1.0 + var_m * denominator)
        above = stats["erb"] > cutoffs
        if not above.any():
            return {}
        c_star = float(cutoffs[above].iloc[-1])

        selected = stats[stats["erb"] > c_star]
        z = selected["beta"] / selected["s2e"] * (selected["erb"] - c_star)
        total = float(z.sum())
        if not total > 0.0:
            return {}
        return {t: float(v / total) for t, v in z.items()}
