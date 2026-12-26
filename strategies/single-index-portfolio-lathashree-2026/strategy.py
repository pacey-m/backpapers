"""Single Index Model optimal stock portfolio (excess return-to-beta cut-off).

Paper: Lathashree B C and Manoj Kumara N V. (2026), "Risk-Return Analysis of
Selected Indian Banking Stocks and Optimal Portfolio Selection Using Sharpe's
Single Index Model", Zenodo. doi:10.5281/zenodo.25597051

Rules (meta.json "rules"):
1. Decide at the last session of each month. Take the month-end adjusted closes
   of the last 13 month-ends (the current one included) and compute 12 simple
   monthly returns for SPY and for every current S&P 500 member.
2. Only members with all 13 month-end closes are candidates. SPY and ^IRX are
   never traded (weight 0).
3. The monthly risk-free rate Rf is the latest available ^IRX close on the
   decision date, divided by 100 and then by 12.
4. For each candidate, compute the mean monthly return R_i, the beta
   b_i = cov(stock, SPY) / var(SPY), the alpha a_i = R_i - b_i * mean(SPY
   return), and the residual variance s2_i = the sample variance (ddof=1) of
   stock return - a_i - b_i * SPY return. Covariance and variance also use
   ddof=1.
5. Keep only candidates with b_i > 0, R_i - Rf > 0 and s2_i > 0.
6. Rank the remaining stocks from highest to lowest excess return-to-beta ratio
   (R_i - Rf) / b_i.
7. Going down the ranking, compute for each position k:
   C_k = var_m * sum_{j<=k}((R_j - Rf) * b_j / s2_j)
         / (1 + var_m * sum_{j<=k}(b_j^2 / s2_j)),
   where var_m is the sample variance of SPY's 12 monthly returns.
8. The cut-off C* is the C_k of the last stock in the ranking whose ratio
   (R_k - Rf) / b_k is greater than C_k. The selected stocks are those ranked
   from the top down to that stock.
9. For each selected stock compute Z_i = (b_i / s2_i) * ((R_i - Rf) / b_i - C*).
   The weight is Z_i divided by the sum of all selected Z_i, so the portfolio is
   long-only and 100% invested, with no cap on any single stock.
10. If no stock qualifies, hold cash. Weights are reset at every month-end and
    stocks that are no longer selected are sold.

Implementation notes
* A month-end close is the close on the last session of each calendar month in
  the window. A stock with no price on any of those 13 sessions is dropped;
  nothing is filled from earlier sessions. (On the engine's one forced initial
  decision, which is not a month-end, the latest close stands in for the current
  month-end close.)
* ^IRX is quoted in percent. Its latest non-missing value in the window is used;
  if there is none, Rf = 0. Negative values are used as they are.
* Ties in the ranking are broken by ticker name.
* If there are fewer than 13 month-ends, SPY is missing one of them or var_m is
  zero, the portfolio is all cash.
* Tiny negative Z values from rounding are clipped to 0.
* lookback = 280 sessions always contains at least 13 month-ends.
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
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[last_of_month].iloc[-(RETURN_MONTHS + 1):]
        if len(month_end) < RETURN_MONTHS + 1 or month_end[MARKET].isna().any():
            return {}

        market_close = month_end[MARKET].to_numpy(dtype=float)
        market = market_close[1:] / market_close[:-1] - 1.0
        var_m = float(np.var(market, ddof=1))
        if not var_m > 0.0:
            return {}

        stocks = month_end.drop(columns=[MARKET, RISK_FREE]).dropna(axis=1, how="any")
        if stocks.shape[1] == 0:
            return {}
        close = stocks.to_numpy(dtype=float)
        returns = close[1:] / close[:-1] - 1.0

        irx = prices[RISK_FREE].dropna()
        rf = float(irx.iloc[-1]) / 100.0 / 12.0 if len(irx) else 0.0

        mean_return = returns.mean(axis=0)
        market_dev = market - market.mean()
        beta = market_dev @ (returns - mean_return) / (RETURN_MONTHS - 1) / var_m
        alpha = mean_return - beta * market.mean()
        residual = returns - alpha - np.outer(market, beta)
        stats = pd.DataFrame(
            {
                "excess": mean_return - rf,
                "beta": beta,
                "s2": residual.var(axis=0, ddof=1),
            },
            index=stocks.columns,
        )

        stats = stats[(stats["beta"] > 0.0) & (stats["excess"] > 0.0) & (stats["s2"] > 0.0)]
        if stats.empty:
            return {}

        # Sort by ticker first, then stably by ratio, so ties rank by ticker.
        stats = stats.assign(ratio=stats["excess"] / stats["beta"])
        stats = stats.sort_index().sort_values("ratio", ascending=False, kind="stable")

        numerator = var_m * (stats["excess"] * stats["beta"] / stats["s2"]).cumsum()
        denominator = 1.0 + var_m * (stats["beta"] ** 2 / stats["s2"]).cumsum()
        c_k = numerator / denominator

        qualifying = np.flatnonzero((stats["ratio"] > c_k).to_numpy())
        if len(qualifying) == 0:
            return {}
        last = int(qualifying[-1])
        cutoff = float(c_k.iloc[last])

        selected = stats.iloc[: last + 1]
        z = (selected["beta"] / selected["s2"] * (selected["ratio"] - cutoff)).clip(lower=0.0)
        total = float(z.sum())
        if not total > 0.0:
            return {}
        return {ticker: float(value / total) for ticker, value in z.items() if value > 0.0}
