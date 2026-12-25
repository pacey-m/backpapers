"""Dividend yield timing of US stocks.

Paper: Fama, E. F. and French, K. R. (1989), "Business conditions and expected
returns on stocks and bonds", Journal of Financial Economics 25, 23-49.
doi:10.1016/0304-405x(89)90095-0

Rules (meta.json "rules"):
1. Decide at the last session of each month, using adjusted daily closes up to
   and including that session. Keep only the dates on which both ^SP500TR and
   ^GSPC have a close.
2. For each session s with 252 earlier sessions, estimate the trailing 12-month
   dividend yield as DY(s) = (TR(s) / TR(s-252)) / (P(s) / P(s-252)) - 1, where
   TR is the ^SP500TR close and P is the ^GSPC close.
3. Take the most recent 420 daily values of DY, including the current one (about
   20 months), and compute their median. If fewer than 420 values are available,
   use all of them, provided there are at least 252. With fewer than 252, hold
   cash.
4. If the current DY is strictly above the median, hold 100% of NAV in SPY.
   Otherwise hold 0% in SPY and keep everything in cash, which earns nothing.
5. ^SP500TR and ^GSPC are signals only and always have zero weight. There is no
   short position and no leverage.
6. The rule is expected to be out of the market about half the time.

Implementation notes
* The two indices are aligned by dropping rows where either is missing, and the
  252-session shift counts rows of this aligned series. Nothing is forward-filled.
* The "current" DY is the latest value of the aligned series. If an index had no
  close on the decision date, that is the last date on which both had one.
* 420 DY values need 672 aligned closes; lookback = 700 leaves a small margin for
  dropped rows.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; the same rule is applied to the data up to that date.
* Rule 6 describes the expected behaviour and imposes nothing on the code.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
TOTAL_RETURN = "^SP500TR"
PRICE = "^GSPC"
YIELD_SESSIONS = 252
MEDIAN_WINDOW = 420
MIN_VALUES = 252


class Strategy(BaseStrategy):
    universe = ["SPY", "^SP500TR", "^GSPC"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        indices = prices[[TOTAL_RETURN, PRICE]].dropna()
        total_growth = indices[TOTAL_RETURN] / indices[TOTAL_RETURN].shift(YIELD_SESSIONS)
        price_growth = indices[PRICE] / indices[PRICE].shift(YIELD_SESSIONS)
        dividend_yield = (total_growth / price_growth - 1.0).dropna()
        recent = dividend_yield.iloc[-MEDIAN_WINDOW:]

        spy_weight = 0.0
        if len(recent) >= MIN_VALUES and float(recent.iloc[-1]) > float(recent.median()):
            spy_weight = 1.0
        return {TRADED: spy_weight, TOTAL_RETURN: 0.0, PRICE: 0.0}
