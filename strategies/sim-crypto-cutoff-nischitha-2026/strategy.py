"""Crypto Single-Index cut-off portfolio against Bitcoin.

Paper: Nischitha S and Manoj Kumara N V. (2026), "Risk-Return Analysis for
Constructing an Optimal Portfolio of Indian Energy, Pharmaceutical and Utility
Stocks: An Application of Sharpe's Single Index Model", Zenodo.
doi:10.5281/zenodo.25564389

Rules (meta.json "rules"):
1. Decide on the last calendar day of each month (UTC). Candidates are ETH-USD,
   XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD, XMR-USD, DASH-USD and
   ETC-USD. BTC-USD is the market index and always has weight 0.
2. Use the last 45 daily simple returns up to and including the decision date
   (46 closes). A coin is considered only if it has all 46 closes, and BTC-USD
   must have them too.
3. The daily hurdle (risk-free) rate is rf = 0.0045 * 12 / 365, which is 0.45%
   a month.
4. For each coin i, compute the mean daily return mean_i. Regress its returns on
   BTC returns by ordinary least squares with an intercept:
   beta_i = cov(r_i, r_btc) / var(r_btc). The residual variance s2_i is the sum
   of squared residuals divided by (45 - 2). var_m is the sample variance
   (ddof = 1) of BTC returns, and cov uses the same ddof.
5. A coin is eligible only if mean_i > rf, beta_i > 0 and s2_i > 0.
6. Rank the eligible coins by excess return to beta,
   ERB_i = (mean_i - rf) / beta_i, from highest to lowest.
7. Going down the ranking, compute for the top k coins
   C_k = var_m * sum((mean_j - rf) * beta_j / s2_j)
         / (1 + var_m * sum(beta_j^2 / s2_j)), with both sums over j = 1..k.
8. The cut-off C* is C_k at the largest k for which ERB_k > C_k. The selected
   coins are those with ERB_i > C*.
9. For each selected coin, Z_i = (beta_i / s2_i) * (ERB_i - C*). Its weight is
   Z_i divided by the sum of all Z, so the portfolio is 100% invested, long
   only, with no leverage and no cap per coin.
10. If no coin is eligible, hold 100% cash until the next month-end.

Implementation notes
* lookback = 46 rows, giving the 45 daily returns. Missing closes are not
  forward-filled: a coin with any NaN in the window is skipped.
* With fewer than 46 rows, a missing BTC close or zero BTC variance, the
  portfolio is all cash. It is also all cash if the sum of Z is not positive.
* ERB ties keep the order of the universe list.
* The engine's one forced initial decision, before the backtest starts, is not a
  month-end; the same calculation is applied to the data up to that date.
"""
from __future__ import annotations

import numpy as np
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
    "XMR-USD",
    "DASH-USD",
    "ETC-USD",
]
N_RETURNS = 45
N_CLOSES = N_RETURNS + 1
RF_DAILY = 0.0045 * 12 / 365


class Strategy(BaseStrategy):
    universe = [MARKET, *CANDIDATES]
    rebalance = "M"
    lookback = N_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}
        window = prices.iloc[-N_CLOSES:]
        if len(window) < N_CLOSES:
            return cash

        btc_close = window[MARKET].to_numpy(dtype=float)
        if not np.isfinite(btc_close).all():
            return cash
        btc = btc_close[1:] / btc_close[:-1] - 1.0
        btc_dev = btc - btc.mean()
        var_m = float((btc_dev ** 2).sum()) / (N_RETURNS - 1)
        if not var_m > 0.0:
            return cash

        # Eligible coins as (ticker, mean return, beta, residual variance, ERB).
        eligible: list[tuple[str, float, float, float, float]] = []
        for coin in CANDIDATES:
            close = window[coin].to_numpy(dtype=float)
            if not np.isfinite(close).all():
                continue
            ret = close[1:] / close[:-1] - 1.0
            mean = float(ret.mean())
            cov = float(((ret - mean) * btc_dev).sum()) / (N_RETURNS - 1)
            beta = cov / var_m
            residuals = (ret - mean) - beta * btc_dev
            s2 = float((residuals ** 2).sum()) / (N_RETURNS - 2)
            if mean > RF_DAILY and beta > 0.0 and s2 > 0.0:
                eligible.append((coin, mean, beta, s2, (mean - RF_DAILY) / beta))
        if not eligible:
            return cash

        # Stable sort: ties stay in universe order.
        ranked = sorted(eligible, key=lambda row: -row[4])

        cutoff = None
        sum_excess = 0.0
        sum_beta = 0.0
        for _, mean, beta, s2, erb in ranked:
            sum_excess += (mean - RF_DAILY) * beta / s2
            sum_beta += beta ** 2 / s2
            c_k = var_m * sum_excess / (1.0 + var_m * sum_beta)
            if erb > c_k:
                cutoff = c_k
        if cutoff is None:
            return cash

        z = {
            coin: (beta / s2) * (erb - cutoff)
            for coin, _, beta, s2, erb in ranked
            if erb > cutoff
        }
        total = sum(z.values())
        if not total > 0.0:
            return cash
        return {t: float(z.get(t, 0.0) / total) for t in self.universe}
