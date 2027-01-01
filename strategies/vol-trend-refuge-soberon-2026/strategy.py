"""S&P 500 volatility target and 210-day trend filter with a Treasury refuge (v7us).

Paper: Soberón, G. (2026), "Protecting an S&P 500 Investment in the Currency You
Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31
Currencies", Zenodo working paper. doi:10.5281/zenodo.25406056

Rules (meta.json "rules"):
1. Trade one equity market, SPY, with an equity exposure w between 0.30 and 1.00.
   The rule never leaves equities completely.
2. Review the equity exposure only on the first trading day of each month, using
   adjusted closes up to and including that day.
3. At the review, fit a GARCH(1,1) with a constant mean and normal innovations
   by maximum likelihood to SPY's latest daily returns in percent (all available
   in the window, at most about 699). Sum the 21 daily variance forecasts, take
   the square root, divide by 100 and multiply by sqrt(252/21) to get the
   annualised volatility. If the fit fails or does not converge, use the sample
   standard deviation of the same returns times sqrt(252).
4. The volatility target exposure is 0.15 divided by the forecast volatility,
   clipped to the range 0.30 to 1.00.
5. Trend filter: if on the review day SPY's close is below its 210-day simple
   moving average (including that day), the target exposure is 0.30.
6. Band: replace the current exposure by the new target only if the two differ by
   at least 0.20 (compared with the previous target exposure, not the drifted
   weight). Before the first review the exposure is 1.00.
7. The part not in equities (1 - w) is held in IEF when IEF's close is above its
   own 210-day simple moving average, and in BIL otherwise.
8. Check the IEF signal every day at the close; a change moves all the
   non-equity money between IEF and BIL, traded at the next session's close.
9. Trade only when a target changes; otherwise return no change. Weights are w in
   SPY and 1 - w in IEF or BIL, with no leverage and no shorts.

Implementation notes
* A review day is a session whose month differs from the previous session's.
* The strategy keeps no state between calls. The previous target exposure is
  recovered from the holdings by undoing the price drift since the last trade,
  so the band is applied to the target, not to the drifted weight:
  - with no IEF or BIL position, the target is 1.00;
  - otherwise the last trade is either the one that opened the IEF/BIL position
    or a later review trade. A later review trade is recognised when undoing
    the drift from its execution session gives that review's own target (within
    MATCH_TOL; the refit sees a slightly shorter history).
* The first call (nothing held) applies the most recent month's review to the
  starting exposure of 1.00, uses today's IEF signal and always trades.
* The GARCH likelihood is maximised with a deterministic Nelder-Mead search.
  The variance recursion starts from the exponentially weighted backcast that
  the arch package uses by default.
* A missing IEF or BIL close leaves that money uninvested.
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = "SPY"
BOND = "IEF"
BILLS = "BIL"

TARGET_VOL = 0.15
MIN_EQUITY = 0.30
MAX_EQUITY = 1.00
BAND = 0.20
BAND_TOL = 1e-9
TREND_DAYS = 210
HORIZON = 21
MATCH_TOL = 0.01

BACKCAST_DAYS = 75
BACKCAST_DECAY = 0.94
MAX_ITER = 2000
F_TOL = 1e-8
X_TOL = 1e-4


def _nelder_mead(
    objective: Callable[[np.ndarray], float], start: np.ndarray, steps: np.ndarray
) -> tuple[np.ndarray, bool]:
    """Minimise ``objective``; return the best point and whether it converged."""
    size = len(start)
    simplex = np.vstack([start, start + np.diag(steps)])
    values = np.array([objective(x) for x in simplex])
    for _ in range(MAX_ITER):
        order = np.argsort(values, kind="stable")
        simplex, values = simplex[order], values[order]
        if values[-1] - values[0] <= F_TOL and np.abs(simplex - simplex[0]).max() <= X_TOL:
            return simplex[0], True
        centroid = simplex[:-1].mean(axis=0)
        reflected = 2.0 * centroid - simplex[-1]
        f_reflected = objective(reflected)
        if f_reflected < values[0]:
            expanded = centroid + 2.0 * (reflected - centroid)
            f_expanded = objective(expanded)
            if f_expanded < f_reflected:
                simplex[-1], values[-1] = expanded, f_expanded
            else:
                simplex[-1], values[-1] = reflected, f_reflected
        elif f_reflected < values[-2]:
            simplex[-1], values[-1] = reflected, f_reflected
        else:
            towards = reflected if f_reflected < values[-1] else simplex[-1]
            contracted = centroid + 0.5 * (towards - centroid)
            f_contracted = objective(contracted)
            if f_contracted < min(f_reflected, values[-1]):
                simplex[-1], values[-1] = contracted, f_contracted
            else:
                simplex[1:] = simplex[0] + 0.5 * (simplex[1:] - simplex[0])
                values[1:] = [objective(x) for x in simplex[1:]]
    return simplex[int(np.argmin(values))], False


def _garch_volatility(returns: np.ndarray) -> float | None:
    """Annualised 21-day GARCH(1,1) forecast from percent returns; None if it fails."""
    mean = float(returns.mean())
    variance = float(returns.var())
    if not math.isfinite(variance) or variance <= 0.0:
        return None
    tau = min(BACKCAST_DAYS, len(returns))
    decay = BACKCAST_DECAY ** np.arange(tau)
    backcast = float(np.sum(decay / decay.sum() * (returns[:tau] - mean) ** 2))

    def unpack(x: np.ndarray) -> tuple[float, float, float, float]:
        mu, scale, a, b = (float(v) for v in x)
        denom = 1.0 + math.exp(a) + math.exp(b)
        omega = math.exp(scale) * variance / denom
        return mu, omega, math.exp(a) / denom, math.exp(b) / denom

    def negative_loglik(x: np.ndarray) -> float:
        if np.abs(x[1:]).max() > 30.0:
            return math.inf
        mu, omega, alpha, beta = unpack(x)
        h = backcast
        last_sq = backcast
        total = 0.0
        for sq in ((returns - mu) ** 2).tolist():
            h = omega + alpha * last_sq + beta * h
            total += math.log(h) + sq / h
            last_sq = sq
        return 0.5 * total if math.isfinite(total) else math.inf

    start = np.array([mean, 0.0, 0.0, math.log(8.0)])
    steps = np.array([0.05, 0.5, 0.5, 0.5])
    best, _ = _nelder_mead(negative_loglik, start, steps)
    # Restart from the first solution to guard against a collapsed simplex.
    best, converged = _nelder_mead(negative_loglik, best, steps)
    if not converged or not math.isfinite(negative_loglik(best)):
        return None

    mu, omega, alpha, beta = unpack(best)
    squares = ((returns - mu) ** 2).tolist()
    h = backcast
    last_sq = backcast
    for sq in squares:
        h = omega + alpha * last_sq + beta * h
        last_sq = sq
    forecast = omega + alpha * last_sq + beta * h
    total = forecast
    for _ in range(HORIZON - 1):
        forecast = omega + (alpha + beta) * forecast
        total += forecast
    return math.sqrt(total) / 100.0 * math.sqrt(252.0 / HORIZON)


def _review_target(close: np.ndarray, position: int) -> float:
    """Target exposure of a review held on row ``position`` (rules 3 to 5)."""
    history = close[: position + 1]
    history = history[np.isfinite(history)]
    if history[-1] < history[-TREND_DAYS:].mean():
        return MIN_EQUITY
    returns = 100.0 * (history[1:] / history[:-1] - 1.0)
    volatility = _garch_volatility(returns)
    if volatility is None:
        volatility = float(returns.std(ddof=1)) / 100.0 * math.sqrt(252.0)
    if volatility <= 0.0:
        return MAX_EQUITY
    return float(min(max(TARGET_VOL / volatility, MIN_EQUITY), MAX_EQUITY))


def _previous_target(
    prices: pd.DataFrame, ctx: Context, refuge: str | None, reviews: list[int]
) -> float:
    """The exposure set at the last trade, with the price drift since then undone."""
    if refuge is None:
        return MAX_EQUITY
    held_equity = ctx.holdings.get(EQUITY, 0.0)
    drifted = held_equity / (held_equity + ctx.holdings[refuge])
    equity = prices[EQUITY].to_numpy()
    other = prices[refuge].to_numpy()
    today = len(prices) - 1
    opened = int(prices.index.searchsorted(ctx.entry_date[refuge]))

    def undo_drift(start: int) -> float:
        relative = (equity[-1] / equity[start]) / (other[-1] / other[start])
        odds = drifted / (1.0 - drifted) / relative
        return float(odds / (1.0 + odds))

    for review in reversed(reviews):
        trade = review + 1
        if trade <= opened or review < TREND_DAYS:
            break
        if trade > today:
            continue
        candidate = undo_drift(trade)
        if abs(candidate - _review_target(equity, review)) <= MATCH_TOL:
            return candidate
    return undo_drift(opened)


def _portfolio(exposure: float, refuge: str, prices: pd.DataFrame) -> dict[str, float]:
    target = {EQUITY: float(exposure), BOND: 0.0, BILLS: 0.0}
    if math.isfinite(float(prices[refuge].iloc[-1])):
        target[refuge] = float(1.0 - exposure)
    return target


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "BIL"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        bond = prices[BOND]
        bond_up = bond.iloc[-1] > bond.iloc[-TREND_DAYS:].mean()
        refuge = BOND if bond_up else BILLS

        months = prices.index.month.to_numpy()
        reviews = (np.flatnonzero(months[1:] != months[:-1]) + 1).tolist()
        today = len(prices) - 1
        equity = prices[EQUITY].to_numpy()

        if not ctx.holdings:
            exposure = MAX_EQUITY
            new_target = _review_target(equity, reviews[-1])
            if abs(new_target - exposure) >= BAND - BAND_TOL:
                exposure = new_target
            return _portfolio(exposure, refuge, prices)

        is_review = today in reviews
        held_refuge = next(
            (t for t in (BOND, BILLS) if ctx.holdings.get(t, 0.0) > 0.0), None
        )
        switch = held_refuge is not None and held_refuge != refuge
        if not is_review and not switch:
            return None

        exposure = _previous_target(prices, ctx, held_refuge, reviews)
        changed = False
        if is_review:
            new_target = _review_target(equity, today)
            if abs(new_target - exposure) >= BAND - BAND_TOL:
                exposure = new_target
                changed = True

        if not changed and not switch:
            return None
        return _portfolio(exposure, refuge, prices)
