"""G10 FX carry with a liquidity-stress filter.

Paper: Mancini, L., Ranaldo, A. and Wrampelmeyer, J. (2013), "Liquidity in the
Foreign Exchange Market: Measurement, Commonality, and Risk Premiums",
The Journal of Finance 68(5), 1805-1841. doi:10.1111/jofi.12053

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed. For each pair, define the currency's
   carry score s as its interest rate minus the USD rate. For X_USD pairs
   (EUR, GBP, AUD, NZD) s = the pair's annual rate difference. For USD_X pairs
   (JPY, CHF, CAD, NOK, SEK) s = minus the pair's rate difference.
2. On the last weekday of each month, rank the nine currencies by s.
3. Liquidity-stress proxy: for each pair, compute the standard deviation of its
   daily log returns over the last 20 sessions, then average across the nine
   pairs. Compute the same proxy for every day of the past 260 sessions. Stress
   is on if today's value is above the 80th percentile of those values.
4. If stress is off: go long the 3 currencies with the highest s and short the
   3 with the lowest s, each at 0.25 of NAV, so gross exposure is 1.5. Express
   long currency X as long X_USD or short USD_X, and short currency X as the
   opposite.
5. If stress is on: all weights are 0 (flat) until the next month-end decision.
6. Hold the positions until the next monthly rebalance.

Implementation notes
* s comes from ctx.carry (r(base) - r(quote), known on the decision date). If
  any of the nine pairs is missing from ctx.carry, the strategy holds nothing.
* The 20-session standard deviation is the sample estimator (ddof=1) on 20
  daily log returns (21 closes), computed with plain numpy arrays.
* "The past 260 sessions" is read as the 260 most recent daily proxy values,
  today's included; the 80th percentile is the linear-interpolation quantile
  (same as pandas' default). Stress is on when today's proxy is strictly above
  it. With fewer than 260 proxy values available, stress is treated as off.
  Proxy values that cannot be computed (missing prices) are skipped.
* Ties in s are broken deterministically by ticker name.
* lookback = 300 weekdays covers 260 proxy values (280 closes needed).
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

X_USD = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_X = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
VOL_WINDOW = 20
PCT_WINDOW = 260
STRESS_QUANTILE = 0.80
N_SIDE = 3
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = X_USD + USD_X
    rebalance = "M"
    lookback = 300

    def _stress_on(self, prices: pd.DataFrame) -> bool:
        px = prices.reindex(columns=self.universe).to_numpy(dtype=float, copy=True)
        px[~(px > 0.0)] = np.nan
        log_ret = np.diff(np.log(px), axis=0)  # (n-1, 9)
        m = log_ret.shape[0] - VOL_WINDOW + 1
        if m < PCT_WINDOW:
            return False
        idx = np.arange(m)[:, None] + np.arange(VOL_WINDOW)[None, :]
        windows = log_ret[idx]  # (m, 20, 9)
        vol = windows.std(axis=1, ddof=1)  # (m, 9), NaN if any return missing
        proxy = vol.mean(axis=1)  # NaN if any pair missing
        proxy = proxy[np.isfinite(proxy)]
        if proxy.shape[0] < PCT_WINDOW:
            return False
        window = proxy[-PCT_WINDOW:]
        threshold = float(np.quantile(window, STRESS_QUANTILE))
        return float(window[-1]) > threshold

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if any(t not in ctx.carry for t in self.universe):
            return flat

        score = {t: float(ctx.carry[t]) for t in X_USD}
        score.update({t: -float(ctx.carry[t]) for t in USD_X})
        if not all(np.isfinite(v) for v in score.values()):
            return flat

        if self._stress_on(prices):
            return flat

        ranked = sorted(self.universe, key=lambda t: (score[t], t))
        lows, highs = ranked[:N_SIDE], ranked[-N_SIDE:]

        out = dict(flat)
        for t in highs:  # long the currency
            out[t] = LEG_WEIGHT if t in X_USD else -LEG_WEIGHT
        for t in lows:  # short the currency
            out[t] = -LEG_WEIGHT if t in X_USD else LEG_WEIGHT
        return out
