"""WTI calendar spread around the index roll with transient cross-impact.

Paper: Yinjun-Wang, V. and Udell, M. (2026), "Convex Modeling of Price Cross-Impact
over Time", arXiv:2609.04712. https://arxiv.org/abs/2609.04712

Rules (meta.json "rules"):
1. Instruments: the nearby leg is CL=F and the deferred leg is CL2=F. On business day t
   the spread position is a single number s_t: weight s_t in CL=F and -s_t in CL2=F, in
   fractions of NAV (NAV stands for the paper's 1 billion dollar gross limit). CL3=F
   always has weight 0.
2. Calendar: business days t = 1, 2, ... are the NYSE sessions of a calendar month. The
   nearby contract's last trading day L is the third session before the 25th of that
   month (if the 25th is not a session, the third session before the last session
   preceding the 25th). T is the business day just before L. s_0 = 0 and s_t = 0 for
   every t >= T, so each month starts and ends flat.
3. Return forecast: for business day t of the planned month, m_t is the mean, over all
   earlier months in the data (expanding window), of the CL=F daily return minus the
   CL2=F daily return on business day t of those months.
4. Volatility and correlation: an exponentially weighted covariance of the daily returns
   of CL=F and CL2=F with decay 0.97 (zero mean), using all data up to the estimation
   date. Volatilities are the square roots of the diagonal and C is the implied 2x2
   correlation matrix. Both stay frozen for the whole month.
5. Simulated volume: total daily dollar volume of the pair is v = q x 1000 x 70, where q
   is the average daily contract volume of CL=F + CL2=F + CL3=F over the prior calendar
   year and 70 dollars per barrel is a fixed price. For business day t, e_t is the number
   of business days remaining until L. The nearby share is
   w_t = 0.8 / (1 + exp((7 - e_t) / 2)); the nearby volume is w_t x v and the deferred
   volume is (1 - w_t) x v.
6. Wednesdays: when business day t is a Wednesday, multiply v by 1.08 and both
   volatilities by 1.02.
7. Impact matrix for day t: gamma_i = sigma_i x 1e9 / v_i (impact scale l_i = 1),
   Gamma_t = diag(gamma_nearby, gamma_deferred), Lambda_t = Gamma_t^(1/2) C Gamma_t^(1/2).
   Lambda_t^(1/2) is its symmetric positive semidefinite square root.
8. Decay over days: k(h) = (1 + h/1)^(-0.5), with h the distance in sessions. G_tt = 1 and
   G_ts = k(|t - s|)/2 for t different from s. With e = (1, -1)',
   Q_ts = G_ts x e' Lambda_t^(1/2) Lambda_s^(1/2) e.
9. Plan: with daily trades d_t = s_t - s_(t-1) for t = 1..T, choose s_1..s_T to maximise
   sum_t m_t s_t - d' Q d - 0.00025 x sum_t |d_t|.
10. Position limit: the two legs are equal and opposite and their combined gross notional
    is at most 100% of NAV, so |s_t| <= 0.5.
11. Tail-risk limit: take the 250 daily spread returns z (CL=F return minus CL2=F return)
    ending at the estimation date. For every t, the 95% CVaR of the loss -s_t x z (the
    average of the worst 5% of scenarios, 12.5 of the 250, the 13th counted at half
    weight) must not exceed 0.005. This gives separate upper bounds for long and short
    s_t, applied together with |s_t| <= 0.5.
12. Execution and timing: the plan for a month is solved once and then followed. The
    estimation date is the second-to-last session of the previous month. At the close of
    session d, set the target weights to the planned holding of the session two ahead
    (business day t of that session's month), so the order fills at the next close and
    the position earns that business day's close-to-close return.

Implementation notes
* The engine keeps no state, so the month's plan is recomputed at each decision from rows
  up to the estimation date only. It therefore comes out the same every time.
* The planned month (and the session two ahead) uses the NYSE holiday rules, including
  the one-off closures of 2018-12-05 and 2025-01-09. Past months are numbered from the
  dates in the data; a first month that starts late is left out of the forecast.
* A business day with no earlier observation has a forecast of 0.
* With fewer than 12 earlier months or 250 spread returns the position is 0.
* For a January plan, q uses the prior year's rows up to the estimation date. If no
  positive volume is available, q = 1,000,000 contracts.
* The convex problem in s_1..s_(T-1) (s_T = 0) is solved by ADMM with z = D s for the
  absolute trade cost and y = s for the position bounds.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

NEAR = "CL=F"
DEFERRED = "CL2=F"
THIRD = "CL3=F"

NAV_DOLLARS = 1e9
CONTRACT_BARRELS = 1000.0
BARREL_PRICE = 70.0
FALLBACK_CONTRACTS = 1_000_000.0
EWMA_DECAY = 0.97
NEAR_SHARE_MAX = 0.8
NEAR_SHARE_MID = 7.0
NEAR_SHARE_SCALE = 2.0
WEDNESDAY = 2
WEDNESDAY_VOLUME = 1.08
WEDNESDAY_VOL = 1.02
DECAY_POWER = 0.5
TRADE_COST = 0.00025
MAX_SPREAD = 0.5
CVAR_LIMIT = 0.005
SCENARIOS = 250
TAIL_SCENARIOS = 12.5
MIN_MONTHS = 12

OBJECTIVE_SCALE = 1e4
RHO = 1.0
MAX_ITERATIONS = 20000
CHECK_EVERY = 25
TOLERANCE = 1e-9
ZERO_POSITION = 1e-6

SPECIAL_CLOSURES = ("2018-12-05", "2025-01-09")


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    return first + pd.Timedelta(days=(weekday - first.day_of_week) % 7 + 7 * (n - 1))


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    g = (b - (b + 8) // 25 + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    offset = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * offset) // 451
    month, day = divmod(h + offset - 7 * m + 114, 31)
    return pd.Timestamp(year, month, day + 1)


def _holidays(year: int) -> list[pd.Timestamp]:
    may_end = pd.Timestamp(year, 5, 31)
    days = [
        _nth_weekday(year, 1, 0, 3),
        _nth_weekday(year, 2, 0, 3),
        _easter(year) - pd.Timedelta(days=2),
        may_end - pd.Timedelta(days=may_end.day_of_week),
        _observed(pd.Timestamp(year, 7, 4)),
        _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 11, 3, 4),
        _observed(pd.Timestamp(year, 12, 25)),
    ]
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week != 5:  # a Saturday New Year is not observed
        days.append(_observed(new_year))
    if year >= 2022:
        days.append(_observed(pd.Timestamp(year, 6, 19)))
    days.extend(pd.Timestamp(d) for d in SPECIAL_CLOSURES)
    return days


def _sessions(month: pd.Period) -> pd.DatetimeIndex:
    days = pd.bdate_range(month.start_time, month.end_time.normalize())
    return days[~days.isin(_holidays(month.year))]


def _cvar(losses: np.ndarray) -> float:
    worst = np.sort(losses)[::-1]
    whole = int(TAIL_SCENARIOS)
    return float((worst[:whole].sum() + (TAIL_SCENARIOS - whole) * worst[whole]) / TAIL_SCENARIOS)


def _bound(cvar: float) -> float:
    return min(MAX_SPREAD, CVAR_LIMIT / cvar) if cvar > 0.0 else MAX_SPREAD


def _solve(forecast: np.ndarray, q_matrix: np.ndarray, lower: float, upper: float) -> np.ndarray:
    """Maximise m's - d'Qd - cost |d|_1 with d = D s and lower <= s <= upper."""
    n = len(forecast)
    diff = np.eye(n + 1, n) - np.eye(n + 1, n, k=-1)  # last row is the unwind, -s_n
    quad = 2.0 * OBJECTIVE_SCALE * diff.T @ q_matrix @ diff
    linear = OBJECTIVE_SCALE * forecast
    threshold = OBJECTIVE_SCALE * TRADE_COST / RHO
    inverse = np.linalg.inv(quad + RHO * (diff.T @ diff + np.eye(n)))

    x = np.zeros(n)
    z = np.zeros(n + 1)
    y = np.zeros(n)
    dual_z = np.zeros(n + 1)
    dual_y = np.zeros(n)
    for iteration in range(1, MAX_ITERATIONS + 1):
        x = inverse @ (linear + RHO * (diff.T @ (z - dual_z) + y - dual_y))
        trades = diff @ x
        shifted = trades + dual_z
        z_new = np.sign(shifted) * np.maximum(np.abs(shifted) - threshold, 0.0)
        y_new = np.clip(x + dual_y, lower, upper)
        dual_z = dual_z + trades - z_new
        dual_y = dual_y + x - y_new
        if iteration % CHECK_EVERY == 0:
            primal = max(np.abs(trades - z_new).max(), np.abs(x - y_new).max())
            dual = RHO * np.abs(diff.T @ (z_new - z) + y_new - y).max()
            if primal < TOLERANCE and dual < TOLERANCE:
                z, y = z_new, y_new
                break
        z, y = z_new, y_new
    return np.clip(x, lower, upper)


class Strategy(BaseStrategy):
    universe = ["CL=F", "CL2=F", "CL3=F"]
    rebalance = "D"
    lookback = 300
    expanding = True
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spread = self._planned_spread(prices, ctx)
        if abs(spread) < ZERO_POSITION:
            return {NEAR: 0.0, DEFERRED: 0.0, THIRD: 0.0}
        return {NEAR: spread, DEFERRED: -spread, THIRD: 0.0}

    def _planned_spread(self, prices: pd.DataFrame, ctx: Context) -> float:
        """The planned s_t of the session two ahead of the decision date."""
        this_month = ctx.date.to_period("M")
        calendar = _sessions(this_month).append(_sessions(this_month + 1))
        target = calendar[calendar > ctx.date][1]
        month = target.to_period("M")
        days = _sessions(month)
        t = int((days <= target).sum())

        up_to_25th = int((days <= pd.Timestamp(month.year, month.month, 25)).sum())
        last_trading = up_to_25th - 3  # business-day number of L
        horizon = last_trading - 1     # T
        if t >= horizon:
            return 0.0

        estimation = _sessions(month - 1)[-2]
        history = prices.loc[prices.index <= estimation, [NEAR, DEFERRED]]
        if len(history) <= SCENARIOS:
            return 0.0

        # Daily returns with each row's business-day number within its month.
        periods = history.index.to_period("M")
        business_day = history.groupby(periods).cumcount().to_numpy() + 1
        returns = history.pct_change().to_numpy()
        valid = np.isfinite(returns).all(axis=1)
        returns_valid = returns[valid]
        spread_returns = returns_valid[:, 0] - returns_valid[:, 1]
        if len(spread_returns) < SCENARIOS or periods[valid].nunique() < MIN_MONTHS:
            return 0.0

        # Return forecast by business day.
        in_forecast = valid.copy()
        if history.index[0] != _sessions(periods[0])[0]:
            in_forecast &= np.asarray(periods != periods[0])
        numbers = business_day[in_forecast]
        values = returns[in_forecast, 0] - returns[in_forecast, 1]
        sums = np.bincount(numbers, weights=values, minlength=horizon)[1:horizon]
        counts = np.bincount(numbers, minlength=horizon)[1:horizon]
        forecast = np.where(counts > 0, sums / np.maximum(counts, 1), 0.0)

        # Frozen volatilities and correlation.
        decay = EWMA_DECAY ** np.arange(len(returns_valid) - 1, -1, -1)
        cov = (returns_valid * decay[:, None]).T @ returns_valid / decay.sum()
        sigma = np.sqrt(np.diag(cov))
        if not (sigma > 0.0).all():
            return 0.0
        corr = np.clip(cov / np.outer(sigma, sigma), -1.0, 1.0)
        np.fill_diagonal(corr, 1.0)

        # Simulated volume, business days 1..T.
        volume = ctx.bars["volume"]
        prior_year = (volume.index.year == month.year - 1) & (volume.index <= estimation)
        totals = volume.loc[prior_year, [NEAR, DEFERRED, THIRD]].sum(axis=1, min_count=3)
        contracts = float(totals.mean())
        if not np.isfinite(contracts) or contracts <= 0.0:
            contracts = FALLBACK_CONTRACTS
        number = np.arange(1, horizon + 1)
        wednesday = np.asarray(days[:horizon].day_of_week == WEDNESDAY)
        total_volume = contracts * CONTRACT_BARRELS * BARREL_PRICE * np.where(wednesday, WEDNESDAY_VOLUME, 1.0)
        remaining = last_trading - number
        share = NEAR_SHARE_MAX / (1.0 + np.exp((NEAR_SHARE_MID - remaining) / NEAR_SHARE_SCALE))
        leg_volume = np.column_stack([share * total_volume, (1.0 - share) * total_volume])
        leg_sigma = sigma[None, :] * np.where(wednesday, WEDNESDAY_VOL, 1.0)[:, None]

        # Impact matrices, their square roots and the decay kernel.
        root_gamma = np.sqrt(leg_sigma * NAV_DOLLARS / leg_volume)
        impact = corr[None, :, :] * root_gamma[:, :, None] * root_gamma[:, None, :]
        eigenvalues, vectors = np.linalg.eigh(impact)
        roots = (vectors * np.sqrt(np.clip(eigenvalues, 0.0, None))[:, None, :]) @ vectors.transpose(0, 2, 1)
        loading = roots @ np.array([1.0, -1.0])
        distance = np.abs(number[:, None] - number[None, :])
        kernel = 0.5 * (1.0 + distance) ** (-DECAY_POWER)
        np.fill_diagonal(kernel, 1.0)
        q_matrix = kernel * (loading @ loading.T)

        # Tail-risk and position bounds.
        scenarios = spread_returns[-SCENARIOS:]
        long_bound = _bound(_cvar(-scenarios))
        short_bound = _bound(_cvar(scenarios))

        plan = _solve(forecast, q_matrix, -short_bound, long_bound)
        return float(plan[t - 1])
