"""Hidden bull-bear filter trend following on G10 currencies.

Paper: Dai, M., Yang, Z., Zhang, Q. and Zhu, Q. J. (2016), "Optimal Trend
Following Trading Rules", Mathematics of Operations Research.
doi:10.1287/moor.2015.0743

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CAD, USD_CHF.
   Decide each weekday (D) from daily closes; use the last 700 sessions of
   history.
2. For each pair compute daily log returns r_t. Let sigma_d be the standard
   deviation of the last 260 returns, and sigma_a = sigma_d*sqrt(260).
3. Two-state drift model: bull drift mu1 = +0.5*sigma_a and bear drift
   mu2 = -0.5*sigma_a (annual, so daily drift = mu/260). The daily switch
   probability in either direction is 1/260.
4. Run a discrete Bayesian (Wonham-type) filter over the available window,
   starting at p=0.5. Each day: predict p' = p*(1-q) + (1-p)*q with q=1/260.
   Then update with Gaussian likelihoods N(r; mu_i/260, sigma_d^2) for the two
   states: p = p'*L1 / (p'*L1 + (1-p')*L2).
5. Expected annual drift m = p*mu1 + (1-p)*mu2. The raw Kelly fraction is
   f = 0.5*m / sigma_a^2 (half Kelly). Clip f to [-1, 1].
6. Target weight of each pair = f / 7, so gross exposure is at most 1.
   Positive means long the pair as written (base against quote), negative
   means short. No cash interest is assumed.
7. Positions are expected to be near fully long or short most of the time,
   flipping when the posterior crosses 0.5.

Implementation notes
* The filter is recomputed from scratch on every decision date over all log
  returns in the window (up to 699 returns from 700 closes), starting at p=0.5.
  No state is kept between calls.
* sigma_d is the sample standard deviation (ddof=1) of the last 260 returns and
  is used as the (constant) volatility for the whole filter run; this is the
  simplest reading of rules 2-4.
* A pair with fewer than 260 returns, or zero / non-finite volatility, gets
  weight 0.
* The Bayesian update is done in log-odds form: with equal variances the
  log-likelihood ratio is ln(L1/L2) = (mu1d - mu2d) * (r - (mu1d + mu2d)/2) /
  sigma_d^2, which avoids underflow of the Gaussian densities.
* Rule 7 is a description of the expected behaviour, not a separate rule: the
  target weight f/7 is returned every session.
* Prices are spot rates; carry is earned/paid by the engine but plays no part
  in the signal.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CAD", "USD_CHF"]
DAYS_PER_YEAR = 260
VOL_WINDOW = 260
DRIFT_MULT = 0.5          # mu1 = +0.5*sigma_a, mu2 = -0.5*sigma_a
SWITCH_PROB = 1.0 / 260.0
KELLY_SCALE = 0.5         # half Kelly
MAX_F = 1.0


def _sigmoid(x: float) -> float:
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def _pair_fraction(close: pd.Series) -> float:
    """Clipped half-Kelly fraction for one pair (0.0 if not computable)."""
    px = close.dropna()
    px = px[px > 0.0]
    rets = np.log(px.to_numpy(dtype=float))
    rets = np.diff(rets)
    rets = rets[np.isfinite(rets)]
    if len(rets) < VOL_WINDOW:
        return 0.0
    sigma_d = float(np.std(rets[-VOL_WINDOW:], ddof=1))
    if not math.isfinite(sigma_d) or sigma_d <= 0.0:
        return 0.0
    sigma_a = sigma_d * math.sqrt(DAYS_PER_YEAR)
    mu1 = DRIFT_MULT * sigma_a
    mu2 = -DRIFT_MULT * sigma_a
    mu1d = mu1 / DAYS_PER_YEAR
    mu2d = mu2 / DAYS_PER_YEAR
    var_d = sigma_d * sigma_d
    q = SWITCH_PROB

    p = 0.5
    for r in rets:
        p_pred = p * (1.0 - q) + (1.0 - p) * q
        llr = (mu1d - mu2d) * (float(r) - 0.5 * (mu1d + mu2d)) / var_d
        logit_pred = math.log(p_pred) - math.log(1.0 - p_pred)
        p = _sigmoid(logit_pred + llr)

    m = p * mu1 + (1.0 - p) * mu2
    f = KELLY_SCALE * m / (sigma_a * sigma_a)
    if not math.isfinite(f):
        return 0.0
    return max(-MAX_F, min(MAX_F, f))


class Strategy(BaseStrategy):
    universe = PAIRS
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = len(PAIRS)
        return {t: float(_pair_fraction(prices[t]) / n) for t in PAIRS}
