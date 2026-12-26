"""Low-minus-high riskiness stocks (Aumann-Serrano measure).

Paper: Bali, T. G., Cakici, N. and Chabi-Yo, F. (2011), "A Generalized Measure
of Riskiness", Management Science. doi:10.1287/mnsc.1110.1373

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date that
   have at least 273 consecutive valid daily adjusted closes ending on that date.
2. For each stock, compute the 252 overlapping 21-session simple returns ending
   on each of the last 252 sessions (return = close[t] / close[t-21] - 1).
3. Build the stock's gamble g: subtract the mean of these 252 returns from each
   of them and add 0.005 (an assumed expected excess return of 0.5% per month,
   the same for every stock).
4. Compute the Aumann-Serrano riskiness R as the unique positive number
   satisfying mean(exp(-g / R)) = 1 over the 252 values of g. Solve for
   a = 1/R > 0 by bisection; a larger a means lower riskiness.
5. Rank the eligible stocks by R. The long leg is the 10% with the lowest R and
   the short leg is the 10% with the highest R (number per leg = floor of
   eligible count / 10).
6. Equal-weight within each leg: the long leg totals +50% of NAV and the short
   leg -50% of NAV.
7. Hold until the next month-end, then recompute. Stocks no longer selected get
   zero weight.

Implementation notes
* A valid close is a present, positive price. Missing prices are not filled.
* If g has no negative value, mean(exp(-a * g)) = 1 has no positive root; such a
  stock is given R = 0 (a = infinity), the lowest riskiness.
* The sign of mean(exp(-a * g)) - 1 is tested through log-mean-exp, which avoids
  overflow. The upper bracket starts at 1 and doubles until it is above the root.
* Equal values of R are ordered by ticker name.
* rules set no minimum number of eligible stocks; with fewer than 10, each leg
  is empty and nothing is held.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there, ending at that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 21
N_RETURNS = 252
N_CLOSES = N_RETURNS + HORIZON
EXPECTED_RETURN = 0.005
LEG_DIVISOR = 10
LEG_TOTAL = 0.50
MAX_DOUBLINGS = 100
BISECTIONS = 60


def _log_mean_exp(a: np.ndarray, g: np.ndarray) -> np.ndarray:
    """log(mean(exp(-a * g))) for each column of g."""
    x = -g * a
    peak = x.max(axis=0)
    return peak + np.log(np.exp(x - peak).mean(axis=0))


def _riskiness(g: np.ndarray) -> np.ndarray:
    """Aumann-Serrano riskiness R of each column of g (0 if it has no loss)."""
    risk = np.zeros(g.shape[1])
    has_loss = g.min(axis=0) < 0.0
    if not has_loss.any():
        return risk
    losers = g[:, has_loss]

    low = np.zeros(losers.shape[1])
    high = np.ones(losers.shape[1])
    for _ in range(MAX_DOUBLINGS):
        below = _log_mean_exp(high, losers) <= 0.0
        if not below.any():
            break
        low = np.where(below, high, low)
        high = np.where(below, high * 2.0, high)

    for _ in range(BISECTIONS):
        mid = 0.5 * (low + high)
        above = _log_mean_exp(mid, losers) > 0.0
        high = np.where(above, mid, high)
        low = np.where(above, low, mid)

    risk[has_loss] = 1.0 / (0.5 * (low + high))
    return risk


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = N_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < N_CLOSES:
            return {}
        window = prices.iloc[-N_CLOSES:]
        valid = (window > 0.0).all(axis=0)
        tickers = sorted(window.columns[valid.to_numpy()])
        per_leg = len(tickers) // LEG_DIVISOR
        if per_leg == 0:
            return {}

        closes = window[tickers].to_numpy(dtype=float)
        returns = closes[HORIZON:] / closes[:-HORIZON] - 1.0
        gamble = returns - returns.mean(axis=0) + EXPECTED_RETURN

        # Stable sort on name-ordered columns: ties are broken by ticker.
        order = np.argsort(_riskiness(gamble), kind="stable")
        size = LEG_TOTAL / per_leg
        target = {tickers[i]: float(size) for i in order[:per_leg]}
        target.update({tickers[i]: float(-size) for i in order[-per_leg:]})
        return target
