"""S&P 500 protection in the spending currency: volatility target and trend filter.

Paper: Soberón, G. (2026), "Protecting an S&P 500 Investment in the Currency You
Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31
Currencies", Zenodo working paper. doi:10.5281/zenodo.25406056

Rules (meta.json "rules"):
1. Split the capital into eight equal sleeves of 1/8 (our choice), one per home
   currency: EUR (6E=F), JPY (6J=F), GBP (6B=F), AUD (6A=F), CAD (6C=F), CHF
   (6S=F), MXN (6M=F) and NZD (6N=F). ES=F stands for the S&P 500. Each sleeve
   runs the same rule independently on its own signal series.
2. For each currency X, build a daily total-return index of the S&P 500 measured
   in X. Its return on day t is r_ES(t) - r_6X(t) + i_X(t-1)/252, where r_ES and
   r_6X are the daily futures returns. The local short rate is i_X =
   roll_yield(6X) - roll_yield(ES) + 0.018, where 0.018 is an assumed S&P 500
   dividend yield (our choice). i_X is limited to between -2% and 15% a year (our
   choice). The index level is the cumulative product of (1 + daily return).
3. Review each sleeve on the first session of every month, using data up to and
   including that close. Fit a GARCH(1,1) with constant mean and normal
   innovations by maximum likelihood to the last 1,000 daily returns (in percent)
   of the sleeve's local-currency index. Sum the 21 daily forecast variances. The
   annualised volatility is sqrt(sum)/100 * sqrt(252/21). If the fit fails or
   does not converge, use the sample standard deviation of the same 1,000 returns
   times sqrt(252).
4. Set the sleeve's target exposure to 0.15 divided by the forecast volatility,
   limited to the range 0.30 to 1.00.
5. Trend filter: if the sleeve's local-currency index on the review day is below
   the simple average of its last 210 daily levels (including that day), the
   target is 0.30 whatever the volatility forecast says.
6. Band: each sleeve's exposure E starts at 1.00. At a review it changes to the
   new target only if the target differs from the previous target exposure E by
   at least 0.20; otherwise E is kept. The comparison uses the previous target,
   not the drifted weight.
7. Positions: a sleeve holds E/8 of NAV long in ES=F and E/8 of NAV short in its
   own currency future. The ES=F weight is the sum of the eight E divided by 8,
   and each currency future weighs -E/8. The part of a sleeve outside the S&P 500
   (1 - E) is local cash, which in this excess-return form needs no position. The
   S&P 500 is never fully exited: exposure stays between 30% and 100%.
8. Trade only on a review day when at least one sleeve's E has changed (and on
   the first review): send all nine target weights. On every other day return no
   change, so that positions drift. Orders fill at the next session's close.

Implementation notes
* The band state is rebuilt on each review day by walking every monthly review
  with at least 1,000 local-index returns, from E = 1.00. Nothing is kept between
  calls and positions are not used for it.
* While nothing is held (the first decision, which need not be a month start),
  the exposures of the latest review are sent.
* Roll yields are forward-filled; day t uses the value of the session before it.
  While either yield has never been known, i_X = 0.
* lookback = 1024: 1,000 returns plus up to one month, so that a review day with
  a full window exists at the first decision.
* GARCH: returns are divided by their sample standard deviation (the likelihood
  is scale-equivariant). The variance recursion starts from an exponentially
  weighted backcast (decay 0.94, first 75 squared residuals), as in the arch
  package. A deterministic Nelder-Mead, restarted once from its first solution,
  maximises the likelihood under omega > 0, alpha >= 0, beta >= 0 and
  alpha + beta < 1. All fits are run side by side in numpy.
* No GARCH is fitted where the trend filter already sets the target to 0.30.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = "ES=F"
SLEEVES = ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F"]

DIVIDEND_YIELD = 0.018
RATE_MIN, RATE_MAX = -0.02, 0.15

FIT_RETURNS = 1000
HORIZON = 21
TARGET_VOL = 0.15
MIN_EXPOSURE, MAX_EXPOSURE = 0.30, 1.00
TREND_DAYS = 210
BAND = 0.20

BACKCAST_DECAY = 0.94
BACKCAST_DAYS = 75
# Parameters are (mu, omega, alpha, beta) of the standardised returns.
START_OMEGA, START_ALPHA, START_BETA = 0.02, 0.08, 0.90
FIRST_STEPS = np.array([0.1, 0.03, -0.05, -0.1])
RESTART_STEPS = np.array([0.02, 0.005, -0.01, -0.01])
MAX_ITERATIONS = 500
F_TOLERANCE = 1e-6
X_TOLERANCE = 1e-4


def _variance(params: np.ndarray, z: np.ndarray, backcast: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Conditional variances and squared residuals, one column per fit."""
    mu, omega, alpha, beta = params.T
    e2 = (z - mu) ** 2
    h = np.empty_like(e2)
    h[0] = omega + (alpha + beta) * backcast
    h[1:] = omega + alpha * e2[:-1]
    for t in range(1, len(h)):
        h[t] += beta * h[t - 1]
    return h, e2


def _negative_log_likelihood(params: np.ndarray, z: np.ndarray, backcast: np.ndarray,
                             which: np.ndarray) -> np.ndarray:
    """Gaussian negative log likelihood (without the constant) of the fits ``which``; inf if infeasible."""
    _, omega, alpha, beta = params.T
    feasible = (omega > 0.0) & (alpha >= 0.0) & (beta >= 0.0) & (alpha + beta < 1.0)
    safe = np.where(feasible[:, None], params, np.array([0.0, 1.0, 0.0, 0.0]))
    h, e2 = _variance(safe, np.take(z, which, axis=1), backcast[which])
    value = 0.5 * (np.log(h) + e2 / h).sum(axis=0)
    return np.where(feasible & np.isfinite(value), value, np.inf)


def _nelder_mead(start: np.ndarray, steps: np.ndarray, z: np.ndarray,
                 backcast: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Independent Nelder-Mead searches run side by side. ``start`` is (fits, 4)."""
    fits = len(start)
    everyone = np.arange(fits)
    simplex = np.repeat(start[:, None, :], 5, axis=1)
    simplex[:, 1:, :] += np.diag(steps)
    values = np.stack([_negative_log_likelihood(simplex[:, k], z, backcast, everyone) for k in range(5)], axis=1)
    converged = np.zeros(fits, dtype=bool)

    for _ in range(MAX_ITERATIONS):
        order = np.argsort(values, axis=1, kind="stable")
        values = np.take_along_axis(values, order, axis=1)
        simplex = np.take_along_axis(simplex, order[:, :, None], axis=1)
        spread = np.abs(simplex - simplex[:, :1]).max(axis=(1, 2))
        converged = (values[:, 4] - values[:, 0] <= F_TOLERANCE) & (spread <= X_TOLERANCE)
        active = np.flatnonzero(~converged)
        if active.size == 0:
            break

        s = simplex[active]
        v = values[active]
        centroid = s[:, :4].mean(axis=1)
        direction = centroid - s[:, 4]
        reflected = centroid + direction
        f_reflected = _negative_log_likelihood(reflected, z, backcast, active)

        expand = f_reflected < v[:, 0]
        accept = ~expand & (f_reflected < v[:, 3])
        outside = ~expand & ~accept & (f_reflected < v[:, 4])
        inside = ~expand & ~accept & ~outside

        # Second trial point: expansion, outside contraction or inside contraction.
        step = np.where(expand, 2.0, np.where(outside, 0.5, -0.5))
        second = centroid + step[:, None] * direction
        f_second = np.full(active.size, np.inf)
        need = np.flatnonzero(~accept)
        if need.size:
            f_second[need] = _negative_log_likelihood(second[need], z, backcast, active[need])

        use_second = ((expand & (f_second < f_reflected))
                      | (outside & (f_second <= f_reflected))
                      | (inside & (f_second < v[:, 4])))
        shrink = (outside | inside) & ~use_second
        keep = np.flatnonzero(~shrink)
        s[keep, 4] = np.where(use_second[:, None], second, reflected)[keep]
        v[keep, 4] = np.where(use_second, f_second, f_reflected)[keep]

        small = np.flatnonzero(shrink)
        if small.size:
            s[small, 1:] = s[small, :1] + 0.5 * (s[small, 1:] - s[small, :1])
            for k in range(1, 5):
                v[small, k] = _negative_log_likelihood(s[small, k], z, backcast, active[small])

        simplex[active] = s
        values[active] = v

    best = np.argmin(values, axis=1)
    return simplex[everyone, best], converged


def _forecast_volatility(windows: np.ndarray) -> np.ndarray:
    """Annualised 21-day GARCH(1,1) volatility of each column of daily returns."""
    percent = 100.0 * windows
    scale = percent.std(axis=0, ddof=1)
    z = percent / np.where(scale > 0.0, scale, 1.0)
    mean = z.mean(axis=0)
    decay = BACKCAST_DECAY ** np.arange(BACKCAST_DAYS)
    decay = decay / decay.sum()
    backcast = (decay[:, None] * (z[:BACKCAST_DAYS] - mean) ** 2).sum(axis=0)

    fits = windows.shape[1]
    start = np.column_stack([mean, np.full(fits, START_OMEGA), np.full(fits, START_ALPHA),
                             np.full(fits, START_BETA)])
    first, _ = _nelder_mead(start, FIRST_STEPS, z, backcast)
    params, converged = _nelder_mead(first, RESTART_STEPS, z, backcast)

    h, e2 = _variance(params, z, backcast)
    _, omega, alpha, beta = params.T
    step = omega + alpha * e2[-1] + beta * h[-1]
    total = step.copy()
    for _ in range(1, HORIZON):
        step = omega + (alpha + beta) * step
        total += step

    ok = converged & (scale > 0.0) & np.isfinite(total) & (total > 0.0)
    garch = np.sqrt(np.where(ok, total, 1.0)) * scale / 100.0 * np.sqrt(252.0 / HORIZON)
    fallback = scale / 100.0 * np.sqrt(252.0)
    return np.where(ok, garch, fallback)


class Strategy(BaseStrategy):
    universe = [EQUITY, *SLEEVES]
    rebalance = "D"
    lookback = FIT_RETURNS + 24
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        # Only a review day can change anything once positions are held.
        if ctx.holdings and ctx.session_of_month != 1:
            return None

        month = np.asarray(prices.index.year) * 12 + np.asarray(prices.index.month)
        month_starts = np.flatnonzero(month[1:] != month[:-1]) + 1
        reviews = month_starts[month_starts >= FIT_RETURNS]
        if reviews.size == 0:
            return None

        returns = self._local_returns(prices, ctx)
        targets = self._targets(returns, reviews)

        exposure = np.ones(len(SLEEVES))
        previous = exposure
        for target in targets:
            previous = exposure
            exposure = np.where(np.abs(target - exposure) >= BAND - 1e-9, target, exposure)

        if ctx.holdings and np.array_equal(exposure, previous):
            return None

        sleeve = 1.0 / len(SLEEVES)
        result = {EQUITY: float(exposure.sum() * sleeve)}
        for ticker, value in zip(SLEEVES, exposure):
            result[ticker] = float(-value * sleeve)
        return result

    def _local_returns(self, prices: pd.DataFrame, ctx: Context) -> np.ndarray:
        """Daily S&P 500 returns in each home currency (rows = sessions; row 0 is zero)."""
        close = prices[self.universe].ffill().to_numpy(dtype=float)
        futures = close[1:] / close[:-1] - 1.0

        if ctx.carry_history is None:
            rate = np.zeros((len(prices), len(SLEEVES)))
        else:
            carry = ctx.carry_history.reindex(columns=self.universe).ffill()
            carry = carry.reindex(prices.index, method="ffill").to_numpy(dtype=float)
            rate = np.clip(carry[:, 1:] - carry[:, :1] + DIVIDEND_YIELD, RATE_MIN, RATE_MAX)
            rate = np.where(np.isnan(rate), 0.0, rate)

        returns = np.zeros((len(prices), len(SLEEVES)))
        returns[1:] = futures[:, :1] - futures[:, 1:] + rate[:-1] / 252.0
        return returns

    def _targets(self, returns: np.ndarray, reviews: np.ndarray) -> np.ndarray:
        """Target exposure of every sleeve (columns) at every review (rows)."""
        levels = np.cumprod(1.0 + returns, axis=0)
        above = np.array([levels[i] >= levels[i - TREND_DAYS + 1:i + 1].mean(axis=0) for i in reviews])
        targets = np.full(above.shape, MIN_EXPOSURE)

        rows, columns = np.nonzero(above)
        if rows.size:
            days = reviews[rows][None, :] + np.arange(1 - FIT_RETURNS, 1)[:, None]
            volatility = _forecast_volatility(returns[days, columns[None, :]])
            targets[rows, columns] = np.clip(TARGET_VOL / np.maximum(volatility, 1e-12),
                                             MIN_EXPOSURE, MAX_EXPOSURE)
        return targets
