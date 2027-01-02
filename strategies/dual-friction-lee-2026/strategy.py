"""Dual-friction cross-asset: path-efficient momentum plus month-end rebalancing flow.

Paper: Lee, J. (2026), "Two Frequencies of Institutional Friction: Path-Efficient
Cross-Asset Momentum and Month-End Rebalancing Flows", Zenodo (working paper).
doi:10.5281/zenodo.25828536

Rules (meta.json "rules"):
1. The strategy has two sleeves on twelve ETFs: SPY, QQQ, IWM, EFA, EEM, VNQ,
   TLT, IEF, TIP, LQD, GLD, DBC. Sleeve 1 is a long-only monthly momentum
   portfolio. Sleeve 2 is a month-end equity-versus-bond spread. ^IRX is used
   only to compute excess returns and always has weight 0.
2. Timing: let T be the last NYSE session of a calendar month and T-k the session
   k sessions before it. There are two decision dates a month. On the close of
   T-6 the combined target with both sleeves is set and fills at the T-5 close.
   On the close of T-1 the sleeve 2 position is removed and the new sleeve 1
   weights are set, and this fills at the T close. On all other sessions return
   no change.
3. Daily excess return of an ETF on session t is its simple return minus rf,
   where rf = max(^IRX close two sessions before t, 0) / 100 / 252.
4. Momentum signal, computed at T-1: for each ETF and each L in 63, 126 and 252
   sessions, SPE(L) is the sum of the last L daily excess returns divided by the
   sum of their absolute values. The ETF's score is the average of the three.
5. Sleeve 1 weights w1: select up to 5 ETFs with the highest scores, only those
   with a score above 0, and let n be the number selected. Each ETF's volatility
   is the standard deviation of its last 60 daily simple returns times sqrt(252),
   with a floor of 0.04. Selected ETFs get (n/5) times their inverse-volatility
   share among the selected. The remaining 1 - n/5 stays in cash. w1 is fixed
   until the next month's T-1.
6. Sleeve 2 gap, computed at T-6: equities E = SPY, IWM, EFA, EEM and bonds
   B = TLT, IEF, LQD. For each basket, take the equal-weighted average of its
   ETFs' simple daily returns for every session from the first session of the
   month through T-6 and compound these averages. D is the compounded equity
   return minus the compounded bond return.
7. Sleeve 2 signal: s = -tanh(D / 0.04).
8. Sleeve 2 weights w2: within each basket, weights u are proportional to
   1 / volatility (60 sessions through T-6, floor 0.04) and sum to 1. Basket
   volatility is the u-weighted average of its ETFs' volatilities. Leg notional
   N = 0.5 * 0.22 / basket volatility, clipped to 0.15 to 0.85. Equity ETFs get
   +s * N_E * u and bond ETFs get -s * N_B * u. If |s| * (N_E + N_B) exceeds
   1.50, scale w2 down to gross 1.50.
9. Sleeve volatilities, updated at each T-1: rebuild from price history the daily
   returns of each unscaled sleeve through that close. Sleeve 1 holds w1 from the
   session after its T close, with weights drifting until the next monthly reset.
   Sleeve 2 holds w2 over sessions T-4 to T, drifting, and returns 0 on all other
   sessions. sigma1 and sigma2 are the standard deviations of the last 252 daily
   sleeve returns times sqrt(252). If fewer than 252 returns exist, use 0.095 for
   sigma1 and 0.045 for sigma2.
10. Sleeve multipliers, set at T-1 and kept until the next T-1:
    m1 = clip((0.085 / sqrt(2)) / sigma1, 0.35, 1.00) and
    m2 = clip((0.085 / sqrt(2)) / sigma2, 0.40, 1.40).
11. Combined target: at T-6 the weights are kappa * (m1 * w1 + m2 * w2), using
    w1, m1 and m2 from the previous month's T-1, and
    kappa = min(1, 2.0 / sum of absolute values of (m1 * w1 + m2 * w2)). At T-1
    the weights are m1 * w1 using the newly computed values, with sleeve 2 at zero.
12. Between the two trades each month, positions are left to drift with market
    prices. Sleeve 2 is therefore held only over sessions T-4 to T.

Implementation notes
* The current month's T comes from ctx.sessions_left_in_month (T-6 means six
  sessions remain, T-1 means one). For past months T is the last row of the month.
* Everything is recomputed from the price window on each decision date. At T-6,
  w1, m1 and m2 are rebuilt with data through the previous month's T-1.
* ^IRX is forward-filled before it is lagged.
* Sleeve returns are simple returns before costs, and cash earns nothing.
* Both sleeve histories start on the session after the T of the first past T-1
  that has 252 excess returns.
* Equal momentum scores are ranked by ticker name.
* If the momentum signal cannot be computed, all weights are zero.
* lookback = 700 sessions covers the 252-session signal, 252 sleeve returns and
  the offsets between decision dates.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ", "TLT", "IEF", "TIP", "LQD", "GLD", "DBC"]
RATE = "^IRX"
EQUITY_IDX = [ETFS.index(t) for t in ("SPY", "IWM", "EFA", "EEM")]
BOND_IDX = [ETFS.index(t) for t in ("TLT", "IEF", "LQD")]

SPREAD_DECISION = 6          # sessions left in the month at T-6
MOMENTUM_DECISION = 1        # sessions left in the month at T-1
SPREAD_HELD_FROM = 4         # sleeve 2 earns returns from T-4 to T

RF_LAG = 2
SPE_WINDOWS = (63, 126, 252)
MAX_HOLDINGS = 5
VOL_WINDOW = 60
VOL_FLOOR = 0.04

GAP_SCALE = 0.04
LEG_RISK = 0.5 * 0.22
MIN_LEG, MAX_LEG = 0.15, 0.85
MAX_SPREAD_GROSS = 1.50

SLEEVE_WINDOW = 252
SLEEVE_TARGET = 0.085 / math.sqrt(2.0)
DEFAULT_SIGMA1, DEFAULT_SIGMA2 = 0.095, 0.045
M1_BOUNDS = (0.35, 1.00)
M2_BOUNDS = (0.40, 1.40)
MAX_GROSS = 2.0


def _vols(returns: np.ndarray, p: int) -> np.ndarray:
    """Annualised volatility of each ETF over the 60 sessions through row p."""
    window = returns[p - VOL_WINDOW + 1 : p + 1]
    return np.maximum(window.std(axis=0, ddof=1) * math.sqrt(252.0), VOL_FLOOR)


def _momentum_weights(returns: np.ndarray, excess: np.ndarray, p: int) -> np.ndarray | None:
    """Sleeve 1 weights decided at row p, or None if the signal cannot be computed."""
    longest = max(SPE_WINDOWS)
    if p < longest - 1:
        return None
    window = excess[p - longest + 1 : p + 1]
    if not np.isfinite(window).all():
        return None
    score = np.zeros(len(ETFS))
    for length in SPE_WINDOWS:
        recent = window[-length:]
        path = np.abs(recent).sum(axis=0)
        score += np.divide(recent.sum(axis=0), path, out=np.zeros(len(ETFS)), where=path > 0.0)
    score /= len(SPE_WINDOWS)

    order = sorted(range(len(ETFS)), key=lambda i: (-score[i], ETFS[i]))
    chosen = [i for i in order if score[i] > 0.0][:MAX_HOLDINGS]
    weights = np.zeros(len(ETFS))
    if chosen:
        inverse = 1.0 / _vols(returns, p)[chosen]
        weights[chosen] = len(chosen) / MAX_HOLDINGS * inverse / inverse.sum()
    return weights


def _spread_weights(returns: np.ndarray, first: int, p: int) -> np.ndarray:
    """Sleeve 2 weights decided at row p (T-6); ``first`` is the month's first row."""
    weights = np.zeros(len(ETFS))
    if first < 1 or p < first or p < VOL_WINDOW:
        return weights
    month = returns[first : p + 1]
    equity = np.prod(1.0 + month[:, EQUITY_IDX].mean(axis=1)) - 1.0
    bond = np.prod(1.0 + month[:, BOND_IDX].mean(axis=1)) - 1.0
    signal = -math.tanh((equity - bond) / GAP_SCALE)

    vols = _vols(returns, p)
    for basket, side in ((EQUITY_IDX, 1.0), (BOND_IDX, -1.0)):
        inverse = 1.0 / vols[basket]
        share = inverse / inverse.sum()
        notional = min(max(LEG_RISK / float(share @ vols[basket]), MIN_LEG), MAX_LEG)
        weights[basket] = side * signal * notional * share

    gross = np.abs(weights).sum()
    if gross > MAX_SPREAD_GROSS:
        weights = weights * (MAX_SPREAD_GROSS / gross)
    return weights


def _drifted_returns(block: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Daily returns of a portfolio set to ``weights`` and left to drift over ``block``."""
    value = 1.0 + (np.cumprod(1.0 + block, axis=0) - 1.0) @ weights
    return value / np.concatenate(([1.0], value[:-1])) - 1.0


def _sleeve_history(
    returns: np.ndarray, excess: np.ndarray, starts: np.ndarray, ends: np.ndarray
) -> tuple[np.ndarray, np.ndarray, int | None]:
    """Unscaled daily returns of both sleeves, and the first row of that history."""
    n = len(returns)
    sleeve1 = np.zeros(n)
    sleeve2 = np.zeros(n)
    start = None
    for k in range(len(ends)):
        end = int(ends[k])
        if start is not None:
            a, b = end - SPREAD_HELD_FROM, min(end, n - 1)
            if a <= b:
                w2 = _spread_weights(returns, int(starts[k]), end - SPREAD_DECISION)
                sleeve2[a : b + 1] = _drifted_returns(returns[a : b + 1], w2)

        p = end - MOMENTUM_DECISION
        if p >= n:
            continue
        w1 = _momentum_weights(returns, excess, p)
        if w1 is None:
            continue
        a = end + 1
        b = min(int(ends[k + 1]), n - 1) if k + 1 < len(ends) else n - 1
        if start is None:
            start = a
        if a <= b:
            sleeve1[a : b + 1] = _drifted_returns(returns[a : b + 1], w1)
    return sleeve1, sleeve2, start


def _multiplier(
    sleeve: np.ndarray, start: int | None, p: int, default_sigma: float, bounds: tuple[float, float]
) -> float:
    """Risk multiplier of one sleeve using its returns through row p."""
    sigma = default_sigma
    if start is not None and p - start + 1 >= SLEEVE_WINDOW:
        sigma = float(sleeve[p - SLEEVE_WINDOW + 1 : p + 1].std(ddof=1)) * math.sqrt(252.0)
    low, high = bounds
    if sigma <= 0.0:
        return high
    return min(max(SLEEVE_TARGET / sigma, low), high)


class Strategy(BaseStrategy):
    universe = ETFS + [RATE]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        left = ctx.sessions_left_in_month
        if left not in (SPREAD_DECISION, MOMENTUM_DECISION):
            return None

        closes = prices[ETFS].to_numpy(dtype=float)
        n = len(closes)
        returns = np.full(closes.shape, np.nan)
        returns[1:] = closes[1:] / closes[:-1] - 1.0
        rate = prices[RATE].ffill().clip(lower=0.0).shift(RF_LAG)
        excess = returns - (rate.to_numpy(dtype=float) / 100.0 / 252.0)[:, None]

        # First row of each month and the position of its T (the current month's T is ahead).
        month = np.asarray(prices.index.year) * 12 + np.asarray(prices.index.month)
        starts = np.flatnonzero(np.concatenate(([True], month[1:] != month[:-1])))
        ends = np.concatenate((starts[1:] - 1, [n - 1 + left]))

        flat = {t: 0.0 for t in self.universe}
        if left == MOMENTUM_DECISION:
            p = n - 1
        elif len(ends) >= 2:
            p = int(ends[-2]) - MOMENTUM_DECISION   # the previous month's T-1
        else:
            return flat

        w1 = _momentum_weights(returns, excess, p)
        if w1 is None:
            return flat
        sleeve1, sleeve2, start = _sleeve_history(returns, excess, starts, ends)
        m1 = _multiplier(sleeve1, start, p, DEFAULT_SIGMA1, M1_BOUNDS)
        target = m1 * w1

        if left == SPREAD_DECISION:
            m2 = _multiplier(sleeve2, start, p, DEFAULT_SIGMA2, M2_BOUNDS)
            target = target + m2 * _spread_weights(returns, int(starts[-1]), n - 1)
            gross = float(np.abs(target).sum())
            if gross > MAX_GROSS:
                target = target * (MAX_GROSS / gross)

        result = {t: float(w) for t, w in zip(ETFS, target)}
        result[RATE] = 0.0
        return result
