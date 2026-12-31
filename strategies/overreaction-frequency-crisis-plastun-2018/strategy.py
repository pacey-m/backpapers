"""Overreaction-count fair value: trading gaps from the implied monthly return.

Paper: Plastun, A., Makarenko, I., Khomutenko, L., Belinska, Y. V. and
Domashenko, M. D. (2018), "Exploring frequency of price overreactions in the
Ukrainian stock market", Investment Management and Financial Innovations
15(3), 157-168. doi:10.21511/imfi.15(3).2018.13

Rules (meta.json "rules"):
1. Instrument: EPOL. Each day compute the log return of the adjusted close,
   ln(P_t / P_{t-1}).
2. A day is a positive overreaction if its log return is above +0.04, and a
   negative overreaction if it is below -0.04. The threshold is fixed.
3. At the last session of each month m, count the positive (OFpos) and negative
   (OFneg) overreaction days in each calendar month, and take each month's log
   return as ln(month-end close / previous month-end close). Fit by ordinary
   least squares, return = a0 + a1*OFneg + a2*OFpos, over the last 30 complete
   months including month m. Month m's implied return is the fitted value, and
   its implied price is the month m-1 closing price times exp(implied return).
   If the 30 months contain no overreaction day at all, there is no signal.
4. Long signal: if month m's actual log return minus its implied return is below
   -1 times the standard deviation of the 30 regression residuals, buy EPOL with
   100% of NAV.
5. Short signal: if the actual log return minus the implied return is above +1
   residual standard deviation, short EPOL with 100% of NAV.
6. Exit: check the close every day after the signal month-end. Close a long once
   the close is at or above the implied price, and close a short once the close
   is at or below it. After an exit, stay flat until a later month-end signal.
7. At each month-end the new month's signal replaces the old one: a long or short
   signal sets the position and the new implied price, and no signal means flat,
   even if the earlier implied price was never reached. With no position the
   capital stays in cash.

Implementation notes
* Stateless: every call rebuilds the signal of the latest completed month-end
  (today if ctx.is_month_end, otherwise the previous month) and checks every
  close since then against its implied price. So an exit stays in force until
  the next month-end, and the signal and the closes share one adjusted basis.
* The residual standard deviation is the sample one (ddof = 1).
* Exits use daily closes only; the trade executes at the next session's close.
* At a month-end a signal is sent as a 100% target, even if the same side is
  already held. On other days a position on the right side is kept untouched
  (None), so it drifts and is not re-traded.
* If no position is held mid-month although the latest signal is still open
  (the engine's first decision), the signal is entered then.
* The earliest month in the window only supplies the base close for the first of
  the 30 returns, so it may be partial. With fewer than 31 month-end closes
  there is no signal.
* lookback = 700 sessions covers 31 month-ends plus the current partial month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EPOL"
THRESHOLD = 0.04
REGRESSION_MONTHS = 30
ENTRY_SDS = 1.0
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["EPOL"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._target(prices[TICKER], ctx)
        held = ctx.holdings.get(TICKER, 0.0)

        if target == 0.0:
            return {TICKER: 0.0} if held != 0.0 else None
        if not ctx.is_month_end and held * target > 0.0:
            return None
        return {TICKER: target}

    def _target(self, close: pd.Series, ctx: Context) -> float:
        """Position wanted after today's close: +1, -1 or 0."""
        months = close.index.to_period("M")
        current = ctx.date.to_period("M")
        completed = months <= current if ctx.is_month_end else months < current

        history = close[completed]
        history_months = months[completed]
        month_close = history.groupby(history_months).last()
        if len(month_close) < REGRESSION_MONTHS + 1:
            return 0.0

        daily = np.log(history / history.shift(1))
        of_neg = (daily < -THRESHOLD).groupby(history_months).sum()
        of_pos = (daily > THRESHOLD).groupby(history_months).sum()
        monthly = np.log(month_close / month_close.shift(1))

        y = monthly.iloc[-REGRESSION_MONTHS:].to_numpy(dtype=float)
        neg = of_neg.iloc[-REGRESSION_MONTHS:].to_numpy(dtype=float)
        pos = of_pos.iloc[-REGRESSION_MONTHS:].to_numpy(dtype=float)
        if neg.sum() + pos.sum() == 0.0:
            return 0.0

        design = np.column_stack([np.ones(REGRESSION_MONTHS), neg, pos])
        coef = np.linalg.lstsq(design, y, rcond=None)[0]
        fitted = design @ coef
        residuals = y - fitted
        band = ENTRY_SDS * float(residuals.std(ddof=1))

        gap = float(residuals[-1])
        implied_price = float(month_close.iloc[-2]) * float(np.exp(fitted[-1]))
        since_signal = close[~completed]

        if gap < -band:
            reached = bool((since_signal >= implied_price).any())
            return 0.0 if reached else POSITION
        if gap > band:
            reached = bool((since_signal <= implied_price).any())
            return 0.0 if reached else -POSITION
        return 0.0
