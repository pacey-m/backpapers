"""AR(1) next-day return sign rule on NVDA and JPM.

Paper: Mandal, S. (2026), "Does News Sentiment Add to Return Forecasts? A
Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels",
arXiv:2611.40394. Only the price-only AR(1) benchmark is replicated.

Rules (meta.json "rules"):
1. Universe: NVDA and JPM. Each stock is handled independently and receives a
   slice of 50% of NAV.
2. Decision time: once per trading day at 'close-1' (15:59 US Eastern). Orders
   fill one minute later, at the 16:00 close.
3. Today's price for each stock is the latest available price at the decision
   time (close of the most recent 1-minute bar). Previous days' prices are
   their daily closes.
4. Daily simple returns: r_d = P_d / P_{d-1} - 1. Today's return uses today's
   price from the previous step and yesterday's daily close.
5. Fit window: the most recent 500 daily returns, ending with today's return.
   If fewer than 250 returns are available, hold no position in that stock.
6. Within the fit window, estimate r_d = a + b * r_{d-1} by ordinary least
   squares, using each consecutive pair of returns in the window.
7. Forecast tomorrow's return as f = a + b * r_today.
8. If f > 0, target weight is +0.5 in that stock. If f < 0, target weight is
   -0.5. If f is exactly 0, target weight is 0.
9. Gross exposure is therefore at most 1.0. Any NAV not in a position is
   uninvested cash and earns nothing.
10. Refit the model every day. Change a position only when the forecast sign
    flips.

Implementation notes
* bar = "1Min". Each day's price is the close of its last 1-minute bar in the
  window: for past sessions that is the bar ending at the close (16:00 or the
  early close), i.e. the daily close; for today (the last day in the window) it
  is the bar ending 15:59, the latest completed bar at the decision. Prices are
  split- and dividend-adjusted by the engine, so NVDA's splits create no fake
  returns.
* lookback = 196,000 one-minute bars: at most 390 bars per session, so this
  always covers today plus at least 501 earlier sessions, i.e. 500+ daily
  returns. The oldest session in the window may be cut off at its start, but
  its last bar (its close) is still present.
* Missing minutes (NaN) are skipped when taking each day's last price.
* OLS: x = returns[:-1], y = returns[1:]; b = cov(x, y) / var(x),
  a = mean(y) - b * mean(x). If var(x) is 0 the target is 0.
* "Change a position only when the forecast sign flips": if the current
  holding already has the target sign (or both are flat), the stock is kept
  as is (None), so it is not rebalanced back to 50% as it drifts. Otherwise
  the target weight (+0.5, -0.5 or 0) is sent. If nothing changes, None.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.5
FIT_WINDOW = 500
MIN_RETURNS = 250


def _sign(x: float) -> int:
    if x > 0.0:
        return 1
    if x < 0.0:
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = ["NVDA", "JPM"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = 196_000

    def _target(self, daily: pd.Series) -> float:
        rets = daily.dropna().pct_change().dropna().to_numpy(dtype=float)
        rets = rets[np.isfinite(rets)]
        if len(rets) < MIN_RETURNS:
            return 0.0
        window = rets[-FIT_WINDOW:]
        x = window[:-1]
        y = window[1:]
        mx = float(x.mean())
        my = float(y.mean())
        sxx = float(((x - mx) ** 2).sum())
        if not sxx > 0.0:
            return 0.0
        b = float(((x - mx) * (y - my)).sum()) / sxx
        a = my - b * mx
        f = a + b * float(window[-1])
        if not np.isfinite(f):
            return 0.0
        return SLICE * _sign(f)

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        # Last price of each day: past days' closes, today's 15:59 price.
        daily = prices.groupby(prices.index.normalize()).last()
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            target = self._target(daily[t])
            current = float(ctx.holdings.get(t, 0.0))
            if _sign(current) == _sign(target):
                out[t] = None
            else:
                out[t] = float(target)
                changed = True
        return out if changed else None
