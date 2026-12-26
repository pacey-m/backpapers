"""Crypto selection by excess return-to-beta (Single Index Model).

Paper: Lathashree B C and Manoj Kumara N V. (2026), "Risk-Return Analysis of
Selected Indian Banking Stocks and Optimal Portfolio Selection Using Sharpe's
Single Index Model", Zenodo. doi:10.5281/zenodo.25597051

Rules (meta.json "rules"):
1. Rebalance at each month-end (the last UTC calendar day of the month).
   BTC-USD is the market proxy only and its weight is always 0. The candidates
   are ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD and
   LINK-USD.
2. Take the last 13 month-end closes, including the decision date, and compute
   12 simple monthly returns for each coin and for BTC. A coin is a candidate
   only if all 13 of its month-end closes exist. If BTC lacks them, hold only
   cash.
3. For each candidate, compute the mean monthly return Ri (arithmetic mean of
   the 12 returns) and beta_i = sample covariance with BTC returns divided by
   the sample variance of BTC returns (var_m), both with ddof = 1.
4. Compute each candidate's residual variance as var_ei = sample variance of
   its returns minus beta_i squared times var_m, with a floor of 0.000001.
5. The risk-free rate is 0. Keep only candidates with Ri > 0 and beta_i > 0,
   and compute their excess return-to-beta ratio ERB_i = Ri / beta_i.
6. Sort the kept candidates by ERB from highest to lowest. For each rank k,
   compute C_k = var_m * sum over j=1..k of (Rj * beta_j / var_ej), divided by
   (1 + var_m * sum over j=1..k of (beta_j^2 / var_ej)).
7. The cut-off C* is C_k at the largest k for which ERB_k > C_k. The selected
   coins are ranks 1 to k.
8. For each selected coin, compute Z_i = (beta_i / var_ei) * (ERB_i - C*). Its
   weight is Z_i divided by the sum of Z over the selected coins, so the
   portfolio is 100% invested, long only, with no per-coin cap. All other coins
   have weight 0.
9. If no candidate has both Ri > 0 and beta_i > 0, hold only cash until the
   next month-end.

Implementation notes
* A month-end close is the last available daily close in each calendar month up
  to and including the decision date. A month with no close stays missing (no
  forward fill). On the engine's forced initial decision, which need not be a
  month-end, the latest close stands in for the current month-end close.
* With fewer than 13 month-ends in the window, everything is held in cash.
* ERB ties keep the candidate order listed in rule 1 (stable sort).
* If no rank satisfies ERB_k > C_k, or the sum of Z is not positive (numerical
  edge cases), hold cash.
* lookback = 400 days, enough to contain 13 month-end closes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "BTC-USD"
CANDIDATES = [
    "ETH-USD",
    "XRP-USD",
    "LTC-USD",
    "BCH-USD",
    "ADA-USD",
    "XLM-USD",
    "TRX-USD",
    "LINK-USD",
]
MONTH_ENDS = 13
VAR_FLOOR = 0.000001


class Strategy(BaseStrategy):
    universe = [MARKET] + CANDIDATES
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTH_ENDS:
            return cash
        closes = month_end.iloc[-MONTH_ENDS:]
        if closes[MARKET].isna().any():
            return cash

        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        market = returns[MARKET]
        var_m = float(market.var(ddof=1))
        if not var_m > 0.0:
            return cash

        # (ticker, Ri, beta_i, var_ei, ERB_i) for every kept candidate.
        kept: list[tuple[str, float, float, float, float]] = []
        for ticker in CANDIDATES:
            if closes[ticker].isna().any():
                continue
            coin = returns[ticker]
            mean = float(coin.mean())
            beta = float(coin.cov(market, ddof=1)) / var_m
            if not (mean > 0.0 and beta > 0.0):
                continue
            var_e = max(float(coin.var(ddof=1)) - beta ** 2 * var_m, VAR_FLOOR)
            kept.append((ticker, mean, beta, var_e, mean / beta))

        ranked = sorted(kept, key=lambda row: row[4], reverse=True)

        sum_return = 0.0
        sum_beta = 0.0
        selected = 0
        cutoff = 0.0
        for k, (_, mean, beta, var_e, erb) in enumerate(ranked, start=1):
            sum_return += mean * beta / var_e
            sum_beta += beta ** 2 / var_e
            c_k = var_m * sum_return / (1.0 + var_m * sum_beta)
            if erb > c_k:
                selected = k
                cutoff = c_k

        z = {
            ticker: (beta / var_e) * (erb - cutoff)
            for ticker, _, beta, var_e, erb in ranked[:selected]
        }
        total = sum(z.values())
        if not total > 0.0:
            return cash

        return {**cash, **{ticker: float(value / total) for ticker, value in z.items()}}
