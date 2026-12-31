"""Overreaction-count gap rule on commodity futures.

Paper: Plastun, A., Makarenko, I., Khomutenko, L., Belinska, Y. V. and
Domashenko, M. D. (2018), "Exploring frequency of price overreactions in the
Ukrainian stock market", Investment Management and Financial Innovations 15(3),
157-168. doi:10.21511/imfi.15(3).2018.13

Rules (meta.json "rules"):
1. Trade six futures independently: CL=F, BZ=F, NG=F, RB=F, HO=F and SI=F (our
   choice of market; the paper applies the idea to the Ukrainian PFTS stock
   index).
2. For each future, compute the daily log return ln(P_t / P_{t-1}). A day is a
   positive overreaction if this return is above +0.04 and a negative
   overreaction if it is below -0.04. The threshold is fixed.
3. For each completed calendar month, let Y be the monthly log return (last close
   of the month against last close of the previous month), N the number of
   negative overreaction days and P the number of positive ones. On each day, fit
   by ordinary least squares Y = a0 + a1*N + a2*P on the latest completed months
   before the current month: at most 33 months, at least 24 (our choice of
   window). Do not trade a future with fewer than 24 months.
4. Each day t, compute the month-to-date log return R_t (close on day t against
   the last close of the previous month) and the counts N_t and P_t from the
   first session of the month through day t. The implied return is
   F_t = a0 + a1*N_t + a2*P_t, and the gap is G_t = R_t - F_t.
5. Entry, when flat: if G_t < -s, go long (undervalued). If G_t > +s, go short
   (overvalued). s is the residual standard deviation of that month's regression,
   sqrt(sum of squared residuals / (n - 3)), with n the number of months used
   (our choice of what counts as a large gap).
6. Exit: close a long on the first day when G_t >= 0, and a short on the first
   day when G_t <= 0, meaning the price has reached the implied value (our choice
   of exact test). After an exit, or on the same day, a new position may open
   under the entry rule.
7. The implied value belongs to one month, so each month starts flat: a position
   left from the previous month is closed at the first decision of the new month
   unless that day's gap gives a new entry (our choice).
8. Each open position has a weight of +1/6 (long) or -1/6 (short) of NAV. Futures
   with no position have zero weight. Gross exposure is at most 1. Signals are
   checked at every daily close; if no future's position changes, make no trade
   (our choice).

Implementation notes
* Stateless: for each future the current month's sessions are replayed in order,
  starting flat, with coefficients and s fitted on the months before it. This
  gives today's target position.
* The target's sign is compared with the sign of the position in ctx.holdings. If
  all six match, nothing is traded. Otherwise the full weight vector is sent, so
  unchanged positions are also reset to 1/6.
* The first month in the window only supplies the previous month-end close; it is
  not a regression observation.
* Non-positive or missing prices are treated as missing: the returns that use
  them are not counted and the replayed position is held for that day.
* The regression uses numpy lstsq, which copes with an all-zero or collinear
  count column. If s is zero or not finite, the future stays flat.
* lookback = 750 sessions covers 33 completed months, the month before them and
  the current month.
* Futures contracts are large, so a small account cannot hold the exact weights.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

THRESHOLD = 0.04
MAX_MONTHS = 33
MIN_MONTHS = 24
PARAMETERS = 3
SLICE = 1.0 / 6.0


def _position(close: pd.Series) -> int:
    """Position (+1, -1 or 0) after replaying the current month up to today."""
    log_close = np.log(close.where(close > 0.0))
    daily = log_close.diff()
    month = close.index.to_period("M")
    current = month[-1]

    month_close = log_close.groupby(month).last()
    monthly = pd.DataFrame(
        {
            "y": month_close.diff(),
            "n": (daily < -THRESHOLD).groupby(month).sum(),
            "p": (daily > THRESHOLD).groupby(month).sum(),
        }
    )
    history = monthly.loc[monthly.index < current].dropna().tail(MAX_MONTHS)
    months = len(history)
    if months < MIN_MONTHS:
        return 0

    y = history["y"].to_numpy(dtype=float)
    x = np.column_stack(
        [
            np.ones(months),
            history["n"].to_numpy(dtype=float),
            history["p"].to_numpy(dtype=float),
        ]
    )
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    residuals = y - x @ coef
    s = math.sqrt(float((residuals ** 2).sum()) / (months - PARAMETERS))
    start = float(month_close.iloc[-2])
    if not math.isfinite(s) or s <= 0.0 or not math.isfinite(start):
        return 0

    in_month = month == current
    month_to_date = log_close[in_month].to_numpy(dtype=float) - start
    negatives = np.cumsum((daily[in_month] < -THRESHOLD).to_numpy())
    positives = np.cumsum((daily[in_month] > THRESHOLD).to_numpy())

    state = 0
    for r, n, p in zip(month_to_date, negatives, positives):
        if not math.isfinite(r):
            continue
        gap = r - (coef[0] + coef[1] * n + coef[2] * p)
        if (state == 1 and gap >= 0.0) or (state == -1 and gap <= 0.0):
            state = 0
        if state == 0:
            if gap < -s:
                state = 1
            elif gap > s:
                state = -1
    return state


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F", "NG=F", "RB=F", "HO=F", "SI=F"]
    rebalance = "D"
    lookback = 750

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = {t: _position(prices[t]) for t in self.universe}
        unchanged = all(
            target[t] == np.sign(ctx.holdings.get(t, 0.0)) for t in self.universe
        )
        if unchanged:
            return None
        return {t: float(target[t] * SLICE) for t in self.universe}
