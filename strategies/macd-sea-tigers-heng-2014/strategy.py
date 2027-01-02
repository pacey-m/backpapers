"""MACD signal-line crossover on Southeast Asian "Tiger Cub" equity markets.

Paper: Heng, P. and Niblock, S. J. (2014), "Trading with Tigers: A Technical
Analysis of Southeast Asian Stock Index Futures", International Economic
Journal 28(4), 679-692. doi:10.1080/10168737.2014.928895

Rules (meta.json "rules"):
1. Four markets are traded independently, each with a sleeve of 25% of NAV:
   Indonesia (EIDO), Malaysia (EWM), the Philippines (EPHE) and Thailand (THD).
   The ETFs and the equal sleeves are our choice; the paper tests each
   country's index futures separately.
2. Every exponential moving average of length n is computed recursively from
   daily closes as EMA(t) = (2/n) x value(t) + (1 - 2/n) x EMA(t-1), with the
   smoothing constant 2/n as the paper prints it. Each average starts at the
   first available value and uses all history up to the decision date (our
   choice).
3. For each ETF, the MACD line is the 12-day EMA of the close minus the 26-day
   EMA of the close.
4. The signal line is the 9-day EMA of the MACD line, using the same recursion.
5. A cross of the MACD line from below to above the signal line sets that sleeve
   to long (+25%). A cross from above to below sets it to short (-25%). If the
   two lines are exactly equal, the previous position is kept (our choice).
6. Positions are stop-and-reverse: each sleeve stays long or short until the
   opposite cross, which closes the old position and opens the new one. At the
   start of the backtest a sleeve takes the direction of its most recent cross
   (our choice).
7. The signal is checked at every daily close and trades follow at the next
   session's close. On days when every held position already matches its signal,
   nothing is changed; otherwise all four sleeves are set to their +25% or -25%
   targets (our choice).

Implementation notes
* expanding = True, so every average is seeded at the first available close and
  uses all history. lookback = 100 sessions is the history the first decision
  needs, which lets the averages settle.
* alpha = 2/n is passed to ewm directly (span= would give 2/(n+1)).
* The direction of the most recent cross is the sign of the latest non-zero
  gap between the MACD and signal lines, so an exact tie keeps the previous
  direction. A sleeve whose lines have never differed has weight 0.
* "Every held position already matches its signal" is read as: each of the four
  sleeves holds the sign its signal asks for. A sleeve that has a signal but no
  position therefore triggers a trade, which covers the first decision.
* Each ETF's averages use its own non-missing closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 12
SLOW = 26
SIGNAL = 9
SLEEVE = 0.25


def _ema(values: pd.Series, length: int) -> pd.Series:
    return values.ewm(alpha=2.0 / length, adjust=False).mean()


def _direction(close: pd.Series) -> float:
    """+1 after an upward cross, -1 after a downward one, 0 if there is no signal."""
    close = close.dropna()
    macd = _ema(close, FAST) - _ema(close, SLOW)
    gap = macd - _ema(macd, SIGNAL)
    unequal = gap[gap != 0.0]
    if unequal.empty:
        return 0.0
    return 1.0 if unequal.iloc[-1] > 0.0 else -1.0


class Strategy(BaseStrategy):
    universe = ["EIDO", "EWM", "EPHE", "THD"]
    rebalance = "D"
    lookback = 100
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        direction = {t: _direction(prices[t]) for t in self.universe}
        if all(float(np.sign(ctx.holdings.get(t, 0.0))) == direction[t] for t in self.universe):
            return None
        return {t: SLEEVE * direction[t] for t in self.universe}
