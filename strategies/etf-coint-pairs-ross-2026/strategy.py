"""Walk-forward cointegration pairs trading in liquid US ETFs.

Paper: Ross, M. M. (2026), "Cost Viability and Cointegration Are Anti-Correlated
in Liquid US ETF Pairs: A ground-truth-validated negative result for
daily-frequency statistical arbitrage", Zenodo. doi:10.5281/zenodo.22059836

Rules (meta.json "rules"):
1. Trade these ten pairs, written P/Q, each on its own: BND/SPAB, AGG/SPAB,
   AGG/BND, VTI/SCHB, LQD/USIG, SCHZ/SPAB, SCHZ/AGG, IGSB/SPSB, VTIP/STIP,
   VCIT/IGIB. They are the author's discoveries from data through 2018 that also
   passed the half-life filter, and the list stays fixed.
2. Each pair gets one tenth of NAV (equal weights across pairs). The slice of a
   pair without a position stays in cash. Weights of a ticker that appears in
   several pairs are added together.
3. Use natural logs of the adjusted daily closes. Over an estimation window,
   regress log P on a constant and log Q by ordinary least squares, giving alpha
   and beta. The spread is S = log P - alpha - beta * log Q.
4. Walk forward in blocks. Estimate on 504 sessions, freeze alpha, beta and the
   spread parameters, and trade the following 126 sessions. Then move forward
   126 sessions and estimate again. The first trading block starts on the first
   session of 2019 and uses the 504 sessions before it (our choice of anchor).
   Before 2019 the strategy holds cash. Every block starts flat, and any
   position left at the end of the previous block is closed (our choice).
5. On each estimation window, fit S_t = a + b * S_(t-1) + e by least squares.
   The mean is mu = a / (1 - b), the stationary standard deviation is
   sd(e) / sqrt(1 - b^2), and the half-life is ln 2 / (-ln b) sessions. If b is
   not strictly between 0 and 1, the pair does not trade in that block.
6. A pair trades in a block only if, on that block's estimation window, both
   hold: the half-life is strictly between 1 and 60 sessions, and the
   Engle-Granger test rejects no cointegration at 5%. The test is an ADF
   regression on S without constant, with the number of lags chosen by AIC from
   0 to ceil(12 * (504/100)^0.25) (our choice of maximum), and its t-statistic
   compared with the MacKinnon 5% cointegration critical value for two
   variables with a constant. A pair that fails stays in cash for the whole
   block.
7. On each session of a trading block, compute z = (S - mu) / stationary
   standard deviation with the frozen values. When flat, go short the spread
   (x = -1) if z > 2 and long the spread (x = +1) if z < -2. Do not open a
   position while |z| > 4 (our choice). When in a position, close it when
   |z| < 0.5, or stop it out when |z| > 4. After either exit, a new entry is
   allowed from the next session under the same entry conditions (our choice).
8. A pair in position x holds P with weight 0.1 * x / (1 + |beta|) and Q with
   weight -0.1 * x * beta / (1 + |beta|), so its gross exposure equals its
   slice. Decisions are made daily on the close. New target weights are sent
   only when some pair's position changes; otherwise nothing is traded (our
   choice).

Implementation notes
* expanding = True: blocks are counted from the first session of 2019, so the
  window must always contain that session.
* Stateless: each pair's position is replayed from the start of the current
  block. The result is compared with the previous session's positions. On the
  first session of a block, any position held at the end of the previous block
  or opened now counts as a change (the old one is closed, and beta is new).
* Exits follow rule 7 literally: a position whose z jumps across zero to
  0.5 <= |z| <= 4 on the other side stays open.
* Critical value (MacKinnon 2010, two variables, constant, T = 504):
  -3.33613 - 6.1101/T - 6.823/T^2.
* AIC compares all lag orders on the sample usable at the maximum lag; the chosen
  order is then refitted on all usable observations. sd(e) divides by n.
* A missing price on a trading session carries the pair's previous position.
  Missing rows are dropped from the estimation window.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    ("BND", "SPAB"), ("AGG", "SPAB"), ("AGG", "BND"), ("VTI", "SCHB"), ("LQD", "USIG"),
    ("SCHZ", "SPAB"), ("SCHZ", "AGG"), ("IGSB", "SPSB"), ("VTIP", "STIP"), ("VCIT", "IGIB"),
]
SLICE = 0.1
FIRST_TRADING_DATE = pd.Timestamp("2019-01-01")
ESTIMATION = 504
BLOCK = 126
MIN_HALF_LIFE = 1.0
MAX_HALF_LIFE = 60.0
ENTRY_Z = 2.0
EXIT_Z = 0.5
STOP_Z = 4.0
MAX_LAG = math.ceil(12.0 * (ESTIMATION / 100.0) ** 0.25)
CRITICAL_T = -3.33613 - 6.1101 / ESTIMATION - 6.823 / ESTIMATION ** 2


def _ols(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Least-squares coefficients and residuals of y on the columns of x."""
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    return coef, y - x @ coef


def _adf_design(spread: np.ndarray, diff: np.ndarray, lags: int, first: int) -> np.ndarray:
    """ADF regressors (lagged level, then lagged differences) for diff[first:]."""
    columns = [spread[first:-1]]
    columns += [diff[first - i:len(diff) - i] for i in range(1, lags + 1)]
    return np.column_stack(columns)


def _adf_t(spread: np.ndarray) -> float:
    """t-statistic of the ADF regression without constant, lags chosen by AIC."""
    diff = np.diff(spread)
    best_lags, best_aic = 0, math.inf
    for lags in range(MAX_LAG + 1):
        target = diff[MAX_LAG:]
        _, resid = _ols(_adf_design(spread, diff, lags, MAX_LAG), target)
        ssr = float(resid @ resid)
        if ssr <= 0.0:
            return 0.0
        aic = len(target) * math.log(ssr / len(target)) + 2.0 * (lags + 1)
        if aic < best_aic:
            best_lags, best_aic = lags, aic

    x = _adf_design(spread, diff, best_lags, best_lags)
    target = diff[best_lags:]
    coef, resid = _ols(x, target)
    sigma2 = float(resid @ resid) / (len(target) - x.shape[1])
    variance = sigma2 * float(np.linalg.pinv(x.T @ x)[0, 0])
    if variance <= 0.0:
        return 0.0
    return float(coef[0]) / math.sqrt(variance)


def _fit(log_p: np.ndarray, log_q: np.ndarray) -> tuple[float, float, float, float] | None:
    """(alpha, beta, mu, stationary sd) on an estimation window; None = no trading."""
    valid = np.isfinite(log_p) & np.isfinite(log_q)
    p, q = log_p[valid], log_q[valid]
    if len(p) <= 3 * MAX_LAG:
        return None
    coef, spread = _ols(np.column_stack([np.ones(len(q)), q]), p)
    alpha, beta = float(coef[0]), float(coef[1])

    ar, resid = _ols(np.column_stack([np.ones(len(spread) - 1), spread[:-1]]), spread[1:])
    a, b = float(ar[0]), float(ar[1])
    if not 0.0 < b < 1.0:
        return None
    half_life = math.log(2.0) / -math.log(b)
    if not MIN_HALF_LIFE < half_life < MAX_HALF_LIFE:
        return None
    sd = math.sqrt(float(np.mean(resid ** 2)) / (1.0 - b ** 2))
    if sd <= 0.0 or not _adf_t(spread) < CRITICAL_T:
        return None
    return alpha, beta, a / (1.0 - b), sd


def _step(position: int, z: float) -> int:
    """The position after seeing today's z."""
    if not math.isfinite(z):
        return position
    if position == 0:
        if ENTRY_Z < abs(z) <= STOP_Z:
            return -1 if z > 0.0 else 1
        return 0
    if abs(z) < EXIT_Z or abs(z) > STOP_Z:
        return 0
    return position


def _replay(log_p: np.ndarray, log_q: np.ndarray, start: int, stop: int) -> tuple[list[int], float]:
    """Positions on rows start..stop-1 of the block beginning at ``start``, and its beta."""
    fit = _fit(log_p[start - ESTIMATION:start], log_q[start - ESTIMATION:start])
    if fit is None:
        return [0] * (stop - start), 0.0
    alpha, beta, mu, sd = fit
    z = (log_p[start:stop] - alpha - beta * log_q[start:stop] - mu) / sd
    positions: list[int] = []
    position = 0
    for value in z:
        position = _step(position, float(value))
        positions.append(position)
    return positions, beta


class Strategy(BaseStrategy):
    universe = ["AGG", "BND", "SPAB", "SCHZ", "VTI", "SCHB", "LQD", "USIG",
                "VTIP", "STIP", "IGSB", "SPSB", "VCIT", "IGIB"]
    rebalance = "D"
    lookback = ESTIMATION
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        first = int(prices.index.searchsorted(FIRST_TRADING_DATE))
        last = len(prices) - 1
        if last < first or first < ESTIMATION:
            return None  # before 2019 (or without a full first window): cash

        block, offset = divmod(last - first, BLOCK)
        start = first + BLOCK * block
        target = {ticker: 0.0 for ticker in self.universe}
        changed = False

        for p, q in PAIRS:
            log_p = np.log(prices[p].to_numpy(dtype=float))
            log_q = np.log(prices[q].to_numpy(dtype=float))
            positions, beta = _replay(log_p, log_q, start, last + 1)
            current = positions[-1]

            if offset > 0:
                changed = changed or current != positions[-2]
            else:
                previous = 0
                if block > 0:
                    previous = _replay(log_p, log_q, start - BLOCK, start)[0][-1]
                # A new block closes the old position, even if it reopens the same side.
                changed = changed or previous != 0 or current != 0

            if current != 0:
                unit = SLICE * current / (1.0 + abs(beta))
                target[p] += unit
                target[q] -= unit * beta

        return target if changed else None
