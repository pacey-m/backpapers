"""Dynamic momentum: avoiding momentum crashes (sector ETF proxy).

Paper: Daniel, K. and Moskowitz, T. J. (2016), "Momentum crashes", Journal of
Financial Economics 122(2), 221-247. doi:10.1016/j.jfineco.2015.12.002

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY. SPY is a signal only
   and always has weight 0.
2. At each month-end (last session of the month), compute each sector ETF's
   formation return as close[t-21] / close[t-252] - 1, measured in sessions.
   This is the 12-month return skipping the most recent month.
3. Base momentum portfolio: rank the 9 ETFs by formation return. The top 3 get
   +1/6 each (long leg totals +0.5); the bottom 3 get -1/6 each (short leg
   totals -0.5); the middle 3 get 0.
4. Variance forecast: rebuild the daily return series of the base momentum
   portfolio over the last 126 sessions. At each past month-end in that window,
   form the portfolio with the same ranking rule, then hold those weights
   through the following month's daily returns. Compute the annualized
   volatility of this series as sigma_wml = std(daily returns) * sqrt(252).
5. Bear-market indicator: IB = 1 if SPY's cumulative return over the past 504
   sessions (close[t] / close[t-504] - 1) is negative; otherwise IB = 0.
6. Market variance state: compute SPY's 126-session realized variance of daily
   returns at date t. Also compute it at each of the previous 252 sessions; call
   the median of these 252 values the median market variance. The market is
   'high variance' if the current value exceeds that median.
7. Mean forecast: if IB = 1 and the market is in a high-variance state (the
   panic state), set mu_hat = 0. Otherwise set mu_hat = 1.
8. Scale: s = mu_hat * 0.10 / sigma_wml, capped at 2.0.
9. Final weight of each ETF = s times its base momentum weight. SPY's weight
   is 0. Any capital not used stays in cash earning the T-bill rate.
10. If sigma_wml is zero, NaN, or cannot be computed, set every weight to 0.

Implementation notes
* All lookbacks are in sessions (row positions). close[t-k] is the row k
  positions before the decision row.
* Ranking ties: sort by formation return (descending), then ticker
  alphabetically.
* Past month-ends are rows whose next row falls in a different calendar month.
  Each daily return in the 126-session window uses the weights formed at the
  latest month-end strictly before that day (held through the next month-end
  inclusive). If any day lacks such a month-end with 252 sessions of history,
  sigma_wml cannot be computed and all weights are 0.
* std uses the sample standard deviation (ddof=1); realized variance of SPY is
  the sample variance (ddof=1) of daily returns over 126 sessions. The median
  uses the 252 values ending at t-1.
* Fewer than 505 rows (needed for the 504-session SPY return) -> all zero.
* lookback = 600 covers the 504-session SPY return, the 252+126 sessions of
  variance history, and the rebuilt momentum series (up to ~23 sessions
  before the 126-session window plus 252 sessions of formation history).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
SIGNAL = "SPY"
FORM_START = 252
SKIP = 21
N_LEG = 3
LEG_WEIGHT = 1.0 / 6.0
VOL_WIN = 126
BEAR_WIN = 504
MKT_VAR_WIN = 126
MEDIAN_WIN = 252
TARGET_VOL = 0.10
MAX_SCALE = 2.0


def _base_weights(px: np.ndarray, i: int) -> np.ndarray | None:
    """Base momentum weights formed at row i, or None if not computable."""
    if i - FORM_START < 0:
        return None
    ret = px[i - SKIP] / px[i - FORM_START] - 1.0
    if not np.all(np.isfinite(ret)):
        return None
    order = sorted(range(len(SECTORS)), key=lambda k: (-ret[k], SECTORS[k]))
    w = np.zeros(len(SECTORS))
    w[order[:N_LEG]] = LEG_WEIGHT
    w[order[-N_LEG:]] = -LEG_WEIGHT
    return w


class Strategy(BaseStrategy):
    universe = SECTORS + [SIGNAL]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zero = {t: 0.0 for t in self.universe}
        n = len(prices)
        if n < max(FORM_START + VOL_WIN, BEAR_WIN + 1):
            return zero

        px = prices[SECTORS].to_numpy(dtype=float)
        base_now = _base_weights(px, n - 1)
        if base_now is None:
            return zero

        # Rebuild the base portfolio's daily returns over the last 126 sessions.
        rets = px[1:] / px[:-1] - 1.0  # rets[j - 1] is the return into row j
        periods = prices.index.to_period("M")
        month_ends = [i for i in range(n - 1) if periods[i] != periods[i + 1]]
        daily = []
        for j in range(n - VOL_WIN, n):
            prior = [m for m in month_ends if m < j]
            if not prior:
                return zero
            w = _base_weights(px, prior[-1])
            if w is None:
                return zero
            daily.append(float(w @ rets[j - 1]))
        sigma = float(np.std(np.array(daily), ddof=1)) * math.sqrt(252.0)
        if not math.isfinite(sigma) or sigma <= 0.0:
            return zero

        # Bear-market indicator and market variance state from SPY.
        spy = prices[SIGNAL]
        spy_np = spy.to_numpy(dtype=float)
        bear_ret = spy_np[-1] / spy_np[-1 - BEAR_WIN] - 1.0
        if not math.isfinite(bear_ret):
            return zero
        bear = bear_ret < 0.0
        rv = spy.pct_change().rolling(MKT_VAR_WIN).var()
        current = float(rv.iloc[-1])
        past = rv.iloc[-(MEDIAN_WIN + 1):-1]
        if not math.isfinite(current) or past.isna().any() or len(past) < MEDIAN_WIN:
            return zero
        high_var = current > float(past.median())

        mu_hat = 0.0 if (bear and high_var) else 1.0
        s = min(mu_hat * TARGET_VOL / sigma, MAX_SCALE)

        out = {t: float(s * base_now[k]) for k, t in enumerate(SECTORS)}
        out[SIGNAL] = 0.0
        return out
