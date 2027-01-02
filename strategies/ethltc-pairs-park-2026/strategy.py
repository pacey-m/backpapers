"""Ether-Litecoin cointegration pairs trading.

Paper: Park, T. (2026), "Statistical Arbitrage Strategies Using Cointegration
Analysis in Cryptocurrency Markets", International Journal of Science and
Research Archive 18(02), 516-529. doi:10.30574/ijsra.2026.18.2.0283

Rules (meta.json "rules"):
1. Use daily closes of ETH-USD and LTC-USD. Every calendar day is a session, and
   the signal is evaluated once a day at that day's close.
2. On each day t, regress ln(ETH close) on a constant and ln(LTC close) by
   ordinary least squares over the 1,035 daily closes ending on t, and take the
   slope as beta. The window length equals the paper's sample, and the trailing
   daily re-estimation is our choice. Do not trade until 1,035 common closes
   exist.
3. With that day's beta, form the spread S = ln(ETH) - beta * ln(LTC) for the
   last 60 days, including day t.
4. Compute z = (S on day t minus the mean of those 60 spread values) divided by
   their standard deviation (sample standard deviation, our choice).
5. When no position is open and z is below -2.0, go long the spread: long ETH and
   short LTC. No position is opened if z is already below -3.0 (our choice).
6. When no position is open and z is above +2.0, go short the spread: short ETH
   and long LTC. No position is opened if z is already above +3.0 (our choice).
7. Close a long-spread position when z reaches or crosses zero (z >= 0), and
   close a short-spread position when z reaches or crosses zero (z <= 0).
8. Stop-loss: close any open position when the absolute value of z exceeds 3.0.
   A new trade may be opened on a later day whenever an entry condition holds
   again (our choice).
9. Each leg has the same dollar size: 20% of NAV long in one coin and 20% of NAV
   short in the other (reading the paper's 20% position limit as applying to each
   leg is our choice). The rest of the capital stays in cash.
10. Between an entry and its exit the position is left unchanged, with no daily
    rebalancing (our choice). If a position is closed and the opposite entry
    condition holds on the same day, reverse into the new trade that day (our
    choice).

Implementation notes
* Days where either close is missing are dropped before the last 1,035 closes are
  taken. ``expanding = True`` only makes enough history available for that; the
  regression always uses exactly the latest 1,035 common closes.
* The open trade's direction is the sign of the held ETH-USD weight. Exits are
  checked first; if the strategy is then flat, entries are checked, which covers
  same-day reversal. A stop-out cannot re-enter that day, because entries need
  |z| <= 3.
* The stop-loss is checked on daily closes only (a close-based stop).
* No change (None) is returned when neither an entry nor an exit fires, when day t
  lacks a close, or when beta or z cannot be computed (zero or non-finite
  standard deviation).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

Y_TICKER = "ETH-USD"
X_TICKER = "LTC-USD"
BETA_WINDOW = 1035
Z_WINDOW = 60
ENTRY_Z = 2.0
STOP_Z = 3.0
LEG_WEIGHT = 0.20


class Strategy(BaseStrategy):
    universe = ["ETH-USD", "LTC-USD"]
    rebalance = "D"
    lookback = BETA_WINDOW
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        common = prices[[Y_TICKER, X_TICKER]].dropna()
        if len(common) < BETA_WINDOW or common.index[-1] != prices.index[-1]:
            return None
        z = self._zscore(common.iloc[-BETA_WINDOW:])
        if z is None:
            return None

        held = ctx.holdings.get(Y_TICKER, 0.0)
        side = 1 if held > 0.0 else -1 if held < 0.0 else 0

        # Exits: mean reached or crossed, or stop-loss.
        closing = side != 0 and (side * z >= 0.0 or abs(z) > STOP_Z)
        if side != 0 and not closing:
            return None

        # Flat (or just closed): check entries.
        new_side = 0
        if ENTRY_Z < abs(z) <= STOP_Z:
            new_side = 1 if z < 0.0 else -1

        if new_side == 0 and not closing:
            return None
        return {Y_TICKER: new_side * LEG_WEIGHT, X_TICKER: -new_side * LEG_WEIGHT}

    def _zscore(self, window: pd.DataFrame) -> float | None:
        """z of today's spread over the last 60 days, using today's beta."""
        y = np.log(window[Y_TICKER].to_numpy(dtype=float))
        x = np.log(window[X_TICKER].to_numpy(dtype=float))
        x_dev = x - x.mean()
        x_var = float(x_dev @ x_dev)
        if not math.isfinite(x_var) or x_var <= 0.0:
            return None
        beta = float(x_dev @ (y - y.mean())) / x_var
        spread = y[-Z_WINDOW:] - beta * x[-Z_WINDOW:]
        std = float(spread.std(ddof=1))
        if not math.isfinite(std) or std <= 0.0:
            return None
        z = float((spread[-1] - spread.mean()) / std)
        return z if math.isfinite(z) else None
