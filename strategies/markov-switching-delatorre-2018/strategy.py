"""Markov-switching regime timing of the S&P 500.

Paper: De la Torre-Torres, O. V., Galeana Figueroa, E. and Álvarez-García, J.
(2018), "Using Markov-Switching models in Italian, British, U.S. and Mexican
equity portfolios: a performance test", Electronic Journal of Applied
Statistical Analysis 11(2), 489-505. doi:10.1285/i20705948v11n2p489

Rules (meta.json "rules"):
1. Decide once a week, on the last trading session of the week (Friday, or the
   previous session if Friday is a holiday). The whole portfolio is in either SPY
   or BIL. ^GSPC is only a signal and always has weight 0.
2. Build the weekly series of S&P 500 (^GSPC) closes, taking the last close of
   each week up to and including the decision date, and compute simple percentage
   returns. Use all the history available (expanding window, from 2015). Make no
   decision and hold nothing until at least 150 weekly returns exist (our choice).
3. Each week, re-estimate by maximum likelihood a two-regime Gaussian
   Markov-switching model on those returns: each regime has its own mean and
   standard deviation, and the 2x2 matrix of regime transition probabilities is
   constant over time.
4. The bad (crisis) regime is the one with the larger estimated standard
   deviation. Take its smoothed probability at the last observation, which is the
   decision week.
5. If that probability is above 0.5, put 100% in BIL. Otherwise put 100% in SPY.
   The portfolio is expected to be out of the stock market in roughly a quarter
   to a third of weeks (our expectation, not a figure from the paper).
6. Trade only when the asset called for differs from the one held. There are no
   stops, filters, short positions or volatility scaling.

Implementation notes
* Weeks run Monday to Sunday; missing ^GSPC values are dropped first. The
  engine's forced first decision may fall mid-week, in which case the latest
  close stands in for that week's close.
* The model is fitted by EM (Baum-Welch): Hamilton filter, Kim smoother, on
  returns in percent. The initial state probability is the smoothed probability
  of the first observation from the previous iteration (0.5 at the start).
* Three fixed starting points: variances of 0.5x and 2x the sample variance with
  p11 = p22 = 0.90 or 0.95, and a split of the observations at the median of
  |return - mean|. The fit with the highest log-likelihood is kept.
* Each regime variance is floored at 5% of the sample variance, and
  probabilities are kept just inside (0, 1), to avoid degenerate fits.
* At the last observation the smoothed probability equals the filtered one.
* The share of weeks in BIL (rule 5) is an expectation, not a constraint.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^GSPC"
STOCKS = "SPY"
BILLS = "BIL"
MIN_RETURNS = 150
THRESHOLD = 0.5
SCALE = 100.0
VAR_FLOOR = 0.05
START_STAYS = (0.90, 0.95)
SPLIT_STAY = 0.90
TOLERANCE = 1e-8
MAX_ITERATIONS = 500
EPS = 1e-6
TINY = 1e-12


def _inside(p: float) -> float:
    return min(max(p, EPS), 1.0 - EPS)


def _hamilton_filter(
    dens1: list[float], dens2: list[float], p11: float, p22: float, first: float
) -> tuple[list[float], list[float], float]:
    """Filtered and predicted probabilities of state 1, and the log-likelihood."""
    filtered: list[float] = []
    predicted: list[float] = []
    loglik = 0.0
    prior = first
    for d1, d2 in zip(dens1, dens2):
        joint = prior * d1
        total = joint + (1.0 - prior) * d2
        post = joint / total
        predicted.append(prior)
        filtered.append(post)
        loglik += math.log(total)
        prior = post * p11 + (1.0 - post) * (1.0 - p22)
    return filtered, predicted, loglik


def _kim_smoother(
    filtered: list[float], predicted: list[float], p11: float, p22: float
) -> tuple[np.ndarray, float, float]:
    """Smoothed probabilities of state 1 and the expected 1->1 and 2->2 transitions."""
    current = filtered[-1]
    smoothed = [current]
    stay1 = 0.0
    stay2 = 0.0
    for t in range(len(filtered) - 2, -1, -1):
        post = filtered[t]
        ratio1 = current / predicted[t + 1]
        ratio2 = (1.0 - current) / (1.0 - predicted[t + 1])
        joint11 = post * p11 * ratio1
        stay1 += joint11
        stay2 += (1.0 - post) * p22 * ratio2
        current = joint11 + post * (1.0 - p11) * ratio2
        smoothed.append(current)
    return np.array(smoothed[::-1]), stay1, stay2


def _fit(
    y: np.ndarray, mu: np.ndarray, var: np.ndarray, stay: float, floor: float
) -> tuple[float, np.ndarray, float]:
    """EM from one start: (log-likelihood, variances, last probability of state 1)."""
    p11 = stay
    p22 = stay
    first = 0.5
    previous = -math.inf
    iteration = 0
    while True:
        log_dens = -0.5 * (np.log(2.0 * math.pi * var)[:, None] + (y - mu[:, None]) ** 2 / var[:, None])
        peak = log_dens.max(axis=0)
        dens = np.exp(log_dens - peak)
        filtered, predicted, loglik = _hamilton_filter(dens[0].tolist(), dens[1].tolist(), p11, p22, first)
        loglik += float(peak.sum())
        if loglik - previous < TOLERANCE or iteration >= MAX_ITERATIONS:
            return loglik, var, filtered[-1]
        previous = loglik
        iteration += 1

        smoothed, stay1, stay2 = _kim_smoother(filtered, predicted, p11, p22)
        probs = np.vstack([smoothed, 1.0 - smoothed])
        totals = np.maximum(probs.sum(axis=1), TINY)
        mu = (probs * y).sum(axis=1) / totals
        var = np.maximum((probs * (y - mu[:, None]) ** 2).sum(axis=1) / totals, floor)
        p11 = _inside(stay1 / max(float(probs[0, :-1].sum()), TINY))
        p22 = _inside(stay2 / max(float(probs[1, :-1].sum()), TINY))
        first = _inside(float(smoothed[0]))


def _crisis_probability(y: np.ndarray) -> float:
    """Probability of the higher-variance regime at the last observation."""
    mean = float(y.mean())
    sample_var = float(y.var())
    floor = VAR_FLOOR * sample_var

    starts = [
        (np.array([mean, mean]), np.array([0.5 * sample_var, 2.0 * sample_var]), stay)
        for stay in START_STAYS
    ]
    distance = np.abs(y - mean)
    wide = distance > np.median(distance)
    groups = (y[~wide], y[wide])
    starts.append((
        np.array([g.mean() for g in groups]),
        np.maximum(np.array([g.var() for g in groups]), floor),
        SPLIT_STAY,
    ))

    fits = [_fit(y, mu, var, stay, floor) for mu, var, stay in starts]
    _, var, last = max(fits, key=lambda fit: fit[0])
    return last if var[0] > var[1] else 1.0 - last


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^GSPC"]
    rebalance = "W"
    expanding = True
    lookback = 730  # sessions: about the 151 weekly closes the first decision needs

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[SIGNAL].dropna()
        weekly = close.groupby(close.index.to_period("W")).last()
        returns = weekly.pct_change().iloc[1:].to_numpy(dtype=float) * SCALE
        if len(returns) < MIN_RETURNS or float(returns.var()) <= 0.0:
            return {ticker: 0.0 for ticker in self.universe}

        target = BILLS if _crisis_probability(returns) > THRESHOLD else STOCKS
        if set(ctx.holdings) == {target}:
            return None
        return {ticker: (1.0 if ticker == target else 0.0) for ticker in self.universe}
