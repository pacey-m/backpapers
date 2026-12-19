"""Relative COVOL Index timing of Bitcoin.

Paper: Pham, S. D., Han, W., Thac Thanh, T. N., Pham, L. and Do, H. X. (2026),
"Good versus bad COVOL in cryptocurrency markets: A measure of asymmetric
common volatility", Journal of International Financial Markets, Institutions
and Money. doi:10.1016/j.intfin.2026.102432

Rules (meta.json "rules"):
1. Each day compute the daily simple returns of the 15 coins. Use only coins
   with full data in the window.
2. Compute the equal-weighted cross-sectional average return m_t of the
   available coins each day. For each coin compute its return r_i,t.
3. Good common volatility over the last 30 days: the average over coins of
   sum over days with m_t>0 of (r_i,t * m_t), floored at 0. This measures
   co-movement with the market on up days.
4. Bad common volatility over the same window: the average over coins of sum
   over days with m_t<0 of (r_i,t * m_t), floored at 0.
5. RCI_t = (good - bad) / (good + bad), in [-1, 1]. Smooth it with a 10-day
   simple moving average.
6. Target weight: BTC-USD = +1.0 if the smoothed RCI > 0, otherwise 0 (cash).
   All other instruments have weight 0.
7. Decide every day at the UTC close. The strategy is expected to be in cash
   roughly 40-50% of the time.

Implementation notes
* Each daily RCI uses its own 30-day window of returns (31 closes). The coins
  used in a window are those with no missing return anywhere in it, and m_t is
  the equal-weighted mean of exactly those coins. At least 5 coins are
  required; otherwise that day's RCI is not computable.
* The floor at 0 is applied to the coin-averaged sum. If good + bad == 0 the
  RCI is 0.
* The smoothed RCI is the mean of the 10 daily RCIs ending at t (windows ending
  t-9 ... t), so 40 closes are needed. If any of the 10 is not computable, the
  strategy holds cash.
* When the target state (long BTC or cash) equals the current holding, the
  strategy returns None so the position is kept without a daily rebalancing
  trade (a 100% BTC position stays 100% of NAV anyway).
* lookback = 45 days (40 needed), short enough for coins that start 2017-11-09.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 30
SMOOTH = 10
MIN_COINS = 5
TRADED = "BTC-USD"
LONG_WEIGHT = 1.0


def _rci(window: pd.DataFrame) -> float | None:
    """Relative COVOL Index for one window of daily returns, or None."""
    full = window.dropna(axis=1, how="any")
    if full.shape[1] < MIN_COINS:
        return None
    m = full.mean(axis=1)
    prod = full.mul(m, axis=0)
    good = max(float(prod[m > 0].sum().mean()), 0.0)
    bad = max(float(prod[m < 0].sum().mean()), 0.0)
    total = good + bad
    if not np.isfinite(total):
        return None
    if total <= 0.0:
        return 0.0
    return (good - bad) / total


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD",
        "ADA-USD", "XLM-USD", "TRX-USD", "XMR-USD", "DASH-USD",
        "ETC-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
    ]
    rebalance = "D"
    lookback = 45

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        returns = prices.pct_change().iloc[1:].replace([np.inf, -np.inf], np.nan)
        n = len(returns)

        signal_long = False
        if n >= WINDOW + SMOOTH - 1:
            values = []
            for k in range(SMOOTH):
                end = n - k
                value = _rci(returns.iloc[end - WINDOW:end])
                if value is None:
                    values = []
                    break
                values.append(value)
            if len(values) == SMOOTH:
                signal_long = float(np.mean(values)) > 0.0

        held_long = ctx.holdings.get(TRADED, 0.0) > 0.0
        others_held = any(t != TRADED for t in ctx.holdings)
        if signal_long == held_long and not others_held:
            return None

        target = {t: 0.0 for t in self.universe}
        target[TRADED] = LONG_WEIGHT if signal_long else 0.0
        return target
