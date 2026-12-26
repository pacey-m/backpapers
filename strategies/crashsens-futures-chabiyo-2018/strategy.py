"""Crash-sensitivity premium across non-equity futures.

Paper: Chabi-Yo, F., Ruenzi, S. and Weigert, F. (2018), "Crash Sensitivity and
the Cross Section of Expected Stock Returns", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109018000121
(The paper studies US stocks; applying its sort to futures is an extension.)

Rules (meta.json "rules"):
1. Universe: the 36 futures other than ES=F. ES=F represents the market, is used
   only to compute the signal, and always has weight 0.
2. Decide on the last session of each month. For each future, take the last 253
   sessions up to and including that date and compute simple daily returns of the
   future and of ES=F from consecutive closes, without forward-filling. Keep only
   days on which both returns exist and are finite (at most 252 pairs). A future
   is eligible if it has at least 100 such pairs and a close on the decision date.
3. Turn each return series in the pair sample into pseudo-observations
   u = rank / (n + 1), using average ranks for ties (u for the future, v for ES=F).
4. Fit to (u, v) a three-part copula mixture: w1 * Clayton(theta1) +
   w2 * Gaussian(rho) + w3 * survival (180-degree rotated) Clayton(theta3), with
   non-negative weights summing to 1. The Clayton density is
   (1+theta) * (u*v)^(-theta-1) * (u^(-theta) + v^(-theta) - 1)^(-2-1/theta).
   The survival Clayton density is the Clayton density evaluated at (1-u, 1-v).
   The Gaussian density is (1-rho^2)^(-1/2) *
   exp(-(rho^2*(x^2+y^2) - 2*rho*x*y) / (2*(1-rho^2))), with x and y the standard
   normal quantiles of u and v.
5. Maximise the log-likelihood by expectation-maximisation. theta1 and theta3 are
   restricted to 60 log-spaced values from 0.05 to 10, and rho to the values from
   -0.95 to 0.95 in steps of 0.025. Start with equal weights, theta1 and theta3 at
   the grid value nearest 1, and rho at the grid value nearest the correlation of
   x and y. In each iteration, compute each observation's probability of belonging
   to each part, set each weight to the mean of those probabilities, and set each
   parameter to the grid value with the highest probability-weighted log density
   for its part. Stop after 200 iterations or when the log-likelihood improves by
   less than 0.000001.
6. The lower tail dependence of the future with the market is
   LTD = w1 * 2^(-1/theta1).
7. Rank the eligible futures from highest to lowest LTD, rounded to 4 decimals.
   Break ties by the rank (Spearman) correlation with ES=F over the same pairs,
   higher correlation ranking higher, and then by ticker in alphabetical order.
8. With N eligible futures and k = floor(N / 3): hold the k highest ranked long,
   each with weight +1/k, and the k lowest ranked short, each with weight -1/k
   (100% long and 100% short notional, gross exposure 2). All other futures and
   ES=F have weight 0. If N is below 15, hold no positions.
9. Hold the weights until the next month-end decision.

Implementation notes
* "Nearest" grid values are by absolute difference (first one on ties).
* If a correlation is undefined (a constant series), it is taken as 0.
* The standard normal quantile uses Acklam's rational approximation.
* Weights are scaled by (1 - 1e-9) so that rounding cannot push gross above 2.
* The engine's forced initial decision (not a month-end) is treated like any other.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "ES=F"
SESSIONS = 253
MIN_PAIRS = 100
MIN_ELIGIBLE = 15
MAX_ITER = 200
TOLERANCE = 1e-6
GROSS_GUARD = 1.0 - 1e-9

THETA_GRID = np.geomspace(0.05, 10.0, 60)
RHO_GRID = np.linspace(-0.95, 0.95, 77)

# Acklam's coefficients for the standard normal quantile.
ACKLAM_A = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
            1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
ACKLAM_B = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
            6.680131188771972e01, -1.328068155288572e01, 1.0]
ACKLAM_C = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
            -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
ACKLAM_D = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
            3.754408661907416e00, 1.0]
ACKLAM_SPLIT = 0.02425


def normal_quantile(p: np.ndarray) -> np.ndarray:
    """Standard normal quantile of probabilities strictly between 0 and 1."""
    q = p - 0.5
    r = q * q
    x = np.polyval(ACKLAM_A, r) * q / np.polyval(ACKLAM_B, r)
    smaller = np.minimum(p, 1.0 - p)
    tail = smaller < ACKLAM_SPLIT
    s = np.sqrt(-2.0 * np.log(smaller[tail]))
    value = np.polyval(ACKLAM_C, s) / np.polyval(ACKLAM_D, s)
    x[tail] = np.where(p[tail] < 0.5, value, -value)
    return x


def clayton_log_density(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Clayton log density, one row per theta in THETA_GRID."""
    theta = THETA_GRID[:, None]
    log_u = np.log(u)[None, :]
    log_v = np.log(v)[None, :]
    a = -theta * log_u
    b = -theta * log_v
    top = np.maximum(a, b)
    log_sum = top + np.log(np.exp(a - top) + np.exp(b - top) - np.exp(-top))
    return np.log1p(theta) - (theta + 1.0) * (log_u + log_v) - (2.0 + 1.0 / theta) * log_sum


def gaussian_log_density(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Gaussian copula log density, one row per rho in RHO_GRID."""
    rho = RHO_GRID[:, None]
    one_minus = 1.0 - rho ** 2
    quad = rho ** 2 * (x ** 2 + y ** 2)[None, :] - 2.0 * rho * (x * y)[None, :]
    return -0.5 * np.log(one_minus) - quad / (2.0 * one_minus)


def correlation(a: np.ndarray, b: np.ndarray) -> float:
    """Pearson correlation; 0 if either series is constant."""
    da = a - a.mean()
    db = b - b.mean()
    scale = math.sqrt(float(da @ da) * float(db @ db))
    if scale <= 0.0:
        return 0.0
    return float(da @ db) / scale


def mixture_terms(weights: np.ndarray, parts: list[np.ndarray],
                  index: list[int]) -> tuple[np.ndarray, np.ndarray, float]:
    """Weighted log densities (3 x n), per-observation log density and log-likelihood."""
    log_w = np.full(3, -np.inf)
    positive = weights > 0.0
    log_w[positive] = np.log(weights[positive])
    joint = np.vstack([log_w[k] + parts[k][index[k]] for k in range(3)])
    top = joint.max(axis=0)
    per_obs = top + np.log(np.exp(joint - top).sum(axis=0))
    return joint, per_obs, float(per_obs.sum())


def lower_tail_dependence(u: np.ndarray, v: np.ndarray) -> float:
    """Fit the Clayton / Gaussian / survival Clayton mixture by EM and return LTD."""
    x = normal_quantile(u)
    y = normal_quantile(v)
    parts = [clayton_log_density(u, v),
             gaussian_log_density(x, y),
             clayton_log_density(1.0 - u, 1.0 - v)]
    theta_start = int(np.argmin(np.abs(THETA_GRID - 1.0)))
    rho_start = int(np.argmin(np.abs(RHO_GRID - correlation(x, y))))
    index = [theta_start, rho_start, theta_start]
    mix = np.full(3, 1.0 / 3.0)
    joint, per_obs, loglik = mixture_terms(mix, parts, index)
    for _ in range(MAX_ITER):
        resp = np.exp(joint - per_obs)
        mix = resp.mean(axis=1)
        mix = mix / mix.sum()
        index = [int(np.argmax(parts[k] @ resp[k])) for k in range(3)]
        joint, per_obs, new_loglik = mixture_terms(mix, parts, index)
        improvement = new_loglik - loglik
        loglik = new_loglik
        if improvement < TOLERANCE:
            break
    return float(mix[0]) * 2.0 ** (-1.0 / float(THETA_GRID[index[0]]))


class Strategy(BaseStrategy):
    universe = [
        "ES=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = SESSIONS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-SESSIONS:]
        returns = (window / window.shift(1) - 1.0).iloc[1:]
        market = returns[MARKET].to_numpy(dtype=float)
        last = window.iloc[-1]

        ranked: list[tuple[float, float, str]] = []
        for ticker in self.universe:
            if ticker == MARKET or not np.isfinite(last[ticker]):
                continue
            own = returns[ticker].to_numpy(dtype=float)
            both = np.isfinite(own) & np.isfinite(market)
            n = int(both.sum())
            if n < MIN_PAIRS:
                continue
            u = pd.Series(own[both]).rank(method="average").to_numpy(dtype=float) / (n + 1)
            v = pd.Series(market[both]).rank(method="average").to_numpy(dtype=float) / (n + 1)
            ltd = lower_tail_dependence(u, v)
            spearman = correlation(u, v)
            ranked.append((-round(ltd, 4), -spearman, ticker))

        target = {ticker: 0.0 for ticker in self.universe}
        count = len(ranked)
        if count < MIN_ELIGIBLE:
            return target

        ranked.sort()
        k = count // 3
        size = GROSS_GUARD / k
        for _, _, ticker in ranked[:k]:
            target[ticker] = size
        for _, _, ticker in ranked[-k:]:
            target[ticker] = -size
        return target
