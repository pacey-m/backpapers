"""Single Index Model optimal stock portfolio.

Paper: Nisarga K J and Manoj Kumara N V (2026), "Risk-Return Analysis for
Constructing an Optimal Portfolio of Indian Banking Stocks: An Application of
Sharpe's Single Index Model", Zenodo. doi:10.5281/zenodo.25599548

Rules (meta.json "rules"):
1. On the last session of each month, take the last 13 month-end adjusted closes
   (including the decision date's) and compute 12 simple monthly returns for SPY
   and for every current S&P 500 member. Skip any stock missing one of the 13
   month-end prices.
2. The monthly risk-free rate Rf is the latest available ^IRX close divided by
   100 and then by 12.
3. For each stock compute the mean monthly return R, beta = sample covariance
   with SPY / sample variance of SPY (var_m), and unsystematic variance
   s2e = sample variance of the stock - beta^2 * var_m (all with 12
   observations, ddof = 1).
4. Keep only stocks with beta > 0, R - Rf > 0 and s2e > 0.000001.
5. Rank the remaining stocks by the excess return-to-beta ratio (R - Rf) / beta,
   from highest to lowest.
6. Going down the ranking, compute for each position i the cumulative cut-off
   C_i = var_m * sum_{j<=i}[(R_j - Rf) * beta_j / s2e_j]
         / (1 + var_m * sum_{j<=i}[beta_j^2 / s2e_j]).
7. The cut-off rate C* is the C_i of the last stock in the ranking whose own
   ratio (R_i - Rf) / beta_i is greater than C_i. The selected stocks are those
   from the top of the ranking down to that stock.
8. For each selected stock compute
   Z_i = (beta_i / s2e_i) * ((R_i - Rf) / beta_i - C*). The target weight is Z_i
   divided by the sum of all selected Z values: long only, fully invested, no
   leverage and no weight cap.
9. SPY and ^IRX always have weight 0. If no stock qualifies, hold cash until the
   next month-end.

Implementation notes
* A month-end close is the price on the last session of a calendar month. It is
  taken from that row as it stands, so a missing price is never forward-filled.
  The decision date is the latest month-end. (At the engine's one forced initial
  decision, which is not a month-end, the latest close stands in for it.)
* Rf uses the last non-missing ^IRX value up to the decision date.
* Ties in the ranking are broken by ticker name.
* Tiny negative Z values from rounding are clipped to 0 before normalising.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RATE = "^IRX"
RETURN_MONTHS = 12
MIN_RESIDUAL_VAR = 0.000001


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "^IRX"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_last_in_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[is_last_in_month].iloc[-(RETURN_MONTHS + 1):]
        rate = prices[RATE].dropna()
        if len(month_end) < RETURN_MONTHS + 1 or rate.empty:
            return {}
        if month_end[MARKET].isna().any():
            return {}

        rf = float(rate.iloc[-1]) / 100.0 / 12.0

        complete = month_end.notna().all()
        stocks = sorted(
            t for t in prices.columns if t not in (MARKET, RATE) and complete[t]
        )
        if not stocks:
            return {}

        closes = month_end[stocks + [MARKET]]
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        market = returns[MARKET]
        stock_returns = returns[stocks]

        var_m = float(market.var(ddof=1))
        if not var_m > 0.0:
            return {}

        mean = stock_returns.mean()
        cov = (
            stock_returns.sub(mean, axis=1)
            .mul(market - market.mean(), axis=0)
            .sum()
            / (RETURN_MONTHS - 1)
        )
        beta = cov / var_m
        s2e = stock_returns.var(ddof=1) - beta ** 2 * var_m
        excess = mean - rf

        table = pd.DataFrame({"beta": beta, "excess": excess, "s2e": s2e})
        keep = (
            (table["beta"] > 0.0)
            & (table["excess"] > 0.0)
            & (table["s2e"] > MIN_RESIDUAL_VAR)
        )
        table = table.loc[keep]
        if table.empty:
            return {}

        # The index is already in ticker order, so a stable sort breaks ties by name.
        ratio = table["excess"] / table["beta"]
        order = ratio.sort_values(ascending=False, kind="stable").index
        table = table.loc[order]
        ratio = ratio.loc[order]

        numerator = var_m * (table["excess"] * table["beta"] / table["s2e"]).cumsum()
        denominator = 1.0 + var_m * (table["beta"] ** 2 / table["s2e"]).cumsum()
        cutoff = numerator / denominator

        above = np.flatnonzero((ratio > cutoff).to_numpy())
        if above.size == 0:
            return {}
        last = int(above[-1])
        c_star = float(cutoff.iloc[last])

        selected = table.iloc[: last + 1]
        z = (selected["beta"] / selected["s2e"]) * (ratio.iloc[: last + 1] - c_star)
        z = z.clip(lower=0.0)
        total = float(z.sum())
        if not total > 0.0:
            return {}

        return {t: float(value / total) for t, value in z.items() if value > 0.0}
