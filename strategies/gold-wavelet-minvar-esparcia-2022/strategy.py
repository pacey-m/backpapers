"""Gold and equity minimum-VaR mix using mid-run wavelet scales.

Paper: Esparcia, C., Jareño, F. and Umar, Z. (2022), "Revisiting the safe haven
role of Gold across time and frequencies during the COVID-19 pandemic", The
North American Journal of Economics and Finance. doi:10.1016/j.najef.2022.101677

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. The portfolio has five equal
   slices of 20%, one for each equity ETF (SPY, EWU, EWG, EWJ, FXI); each slice
   is split between that ETF and GLD.
2. Compute daily simple returns from adjusted closes for the six ETFs, using
   data up to and including the decision date.
3. For each return series compute causal Haar wavelet coefficients at levels
   j = 3 and j = 4: with h = 2^(j-1) (4 and 8 sessions), W_j(t) = 0.5 * (mean of
   the returns over sessions t-h+1..t minus mean of the returns over sessions
   t-2h+1..t-h).
4. Take the most recent 252 values of W_3 and of W_4 (this needs 267 daily
   returns). For each series estimate, at each level, the variance as the mean
   of W_j squared, and for each equity ETF with GLD the covariance as the mean
   of the product of their W_j (zero mean assumed). The mid-run variance and
   covariance are the sums of the level 3 and level 4 values.
5. Value-at-risk is taken as Gaussian with zero mean, so the minimum-VaR mix is
   the minimum-variance mix. For each equity ETF E, the gold share is
   g = (var_E - cov_EG) / (var_E + var_G - 2*cov_EG), clipped to the range 0 to 1.
   If the denominator is not positive, use g = 0.5.
6. Target weight of equity ETF E is 0.20 * (1 - g_E). Target weight of GLD is the
   sum over the five slices of 0.20 * g_E.
7. The portfolio is long only, unlevered and fully invested. If there are not yet
   267 returns for all six ETFs, hold cash.

Implementation notes
* Rows with a missing price for any of the six ETFs are dropped before the
  returns are computed, and the last 267 returns (268 closes) are used.
* The wavelet filter only looks backwards (trailing rolling means).
* The engine's forced initial decision, which is not a month-end, is computed in
  the same way from the data up to that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITIES = ["SPY", "EWU", "EWG", "EWJ", "FXI"]
GOLD = "GLD"
SLICE = 0.20
LEVELS = (3, 4)
COEFFICIENTS = 252
RETURNS_NEEDED = 267
DEFAULT_GOLD_SHARE = 0.5


class Strategy(BaseStrategy):
    universe = ["SPY", "EWU", "EWG", "EWJ", "FXI", "GLD"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe].dropna()
        returns = closes.pct_change().iloc[1:]
        if len(returns) < RETURNS_NEEDED:
            return {}
        returns = returns.iloc[-RETURNS_NEEDED:]

        variance = pd.Series(0.0, index=self.universe)
        covariance = pd.Series(0.0, index=self.universe)  # each series with GLD
        for level in LEVELS:
            h = 2 ** (level - 1)
            mean = returns.rolling(h).mean()
            wavelet = (0.5 * (mean - mean.shift(h))).iloc[-COEFFICIENTS:]
            variance = variance + (wavelet ** 2).mean()
            covariance = covariance + wavelet.mul(wavelet[GOLD], axis=0).mean()

        targets: dict[str, float] = {}
        gold_weight = 0.0
        for ticker in EQUITIES:
            var_e = float(variance[ticker])
            cov_eg = float(covariance[ticker])
            denominator = var_e + float(variance[GOLD]) - 2.0 * cov_eg
            if denominator > 0.0:
                share = min(max((var_e - cov_eg) / denominator, 0.0), 1.0)
            else:
                share = DEFAULT_GOLD_SHARE
            targets[ticker] = SLICE * (1.0 - share)
            gold_weight += SLICE * share
        targets[GOLD] = gold_weight
        return targets
