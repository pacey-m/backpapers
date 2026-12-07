"""Turn of the month in uptrends (SPY, 10-month trend filter).

Paper: Mthembu, S. (2026), "Six Remixed Anomalies, One Frozen Test:
Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the
Month Does Not", Zenodo. doi:10.5281/zenodo.24629009

Rules (meta.json "rules"):
1. Universe: SPY only. Rebalance daily: each session the strategy returns a
   target weight of 1.0 or 0.0 in SPY, and the rest is uninvested cash.
2. Number each month's sessions relative to the turn of the month on the NYSE
   calendar. Session -1 is the last trading day of the month, -2 the one before
   it, -3 the one before that. Session +1 is the first trading day of the next
   month, +2 the second, +3 the third.
3. Turn-of-the-month window: the strategy should earn SPY's close-to-close
   returns on sessions -1, +1, +2 and +3. It must therefore hold SPY at the
   closes of sessions -2, -1, +1 and +2, and be flat from the close of session +3.
4. Trades execute at the next session's close. So the target weight is 1.0 on
   decision dates -3, -2, -1 and +1, and 0.0 on every other decision date,
   starting with session +2.
5. Trend filter, evaluated on decision date -3 (the entry decision) and kept
   unchanged until the window ends. Take the last session close of each of the
   9 most recent completed calendar months, plus the current close. The
   10-month moving average is the simple mean of these 10 prices. The market is
   in an uptrend if the current SPY close is strictly above this average.
6. If the filter shows an uptrend on decision date -3, use the window weights
   above for that turn of the month. If it does not, the target weight is 0.0
   throughout that window and SPY is not held until the next month's check.
7. There is no leverage and no shorting. Outside the window the portfolio is
   entirely in cash, which earns nothing.

Implementation notes
* The session position comes from the engine's NYSE calendar in ``ctx``:
  -3/-2/-1 are ``sessions_left_in_month`` 2/1/0, and +1 is
  ``session_of_month`` 1. No price look-ahead is involved.
* To stay stateless, the filter is recomputed on every window decision from the
  row of ``prices`` that was session -3 (the current row on -3, one row back on
  -2, two on -1, three on +1). This gives exactly the decision taken on -3 and
  keeps it fixed through the window. At the engine's forced first decision (which
  may fall inside a window) the same -3 filter is applied, so that window is
  traded as if it had been entered on -3.
* If fewer than 9 completed calendar months precede the -3 session in the
  window, or a price is missing, the window is treated as flat.
* lookback = 260 sessions (about 12 months) always covers 9 completed months
  before a -3 session that lies up to 3 rows back.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SMA_COMPLETED_MONTHS = 9
IN_WEIGHT = 1.0


def _uptrend_at(close: pd.Series) -> bool:
    """Trend filter evaluated at the last row of ``close`` (the -3 session)."""
    close = close.dropna()
    if close.empty:
        return False
    current = float(close.iloc[-1])
    periods = close.index.to_period("M")
    month_end = close.groupby(periods).last()
    completed = month_end[month_end.index < periods[-1]]
    if len(completed) < SMA_COMPLETED_MONTHS:
        return False
    values = [float(v) for v in completed.iloc[-SMA_COMPLETED_MONTHS:]] + [current]
    if not all(math.isfinite(v) for v in values):
        return False
    sma = sum(values) / len(values)
    return current > sma


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Rows back from the current decision to session -3 of this window.
        if ctx.sessions_left_in_month == 2:
            back = 0  # session -3
        elif ctx.sessions_left_in_month == 1:
            back = 1  # session -2
        elif ctx.sessions_left_in_month == 0:
            back = 2  # session -1
        elif ctx.session_of_month == 1:
            back = 3  # session +1
        else:
            return {TICKER: 0.0}

        close = prices[TICKER]
        if len(close) <= back:
            return {TICKER: 0.0}
        at_entry = close.iloc[: len(close) - back]
        return {TICKER: IN_WEIGHT if _uptrend_at(at_entry) else 0.0}
