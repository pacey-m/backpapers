"""Quintile momentum long-short on S&P 500 stocks (JSE anomaly study).

Paper: Hoffman, A. J. (2012), "Stock return anomalies: Evidence from the
Johannesburg Stock Exchange", Investment Analysts Journal.
doi:10.1080/10293523.2012.11082542

Rules (meta.json "rules"):
1. Universe: the members of the S&P 500 as of each decision date, including
   companies that later left the index, were acquired or failed.
2. Decide on the last session of each month, using only closes up to that date,
   and hold the new portfolio until the next month-end decision.
3. A stock is eligible only if it has at least 24 months of price history:
   month-end closes exist for the current month-end and each of the 23 before it
   (the paper's 24-month minimum listing period, applied at each decision date,
   our choice).
4. Momentum signal for each eligible stock: the adjusted close at the month-end
   one month ago divided by the adjusted close at the month-end twelve months
   ago, minus 1. The latest month is skipped, so the signal covers eleven
   monthly returns.
5. Rank the eligible stocks by the signal and split them into five groups with
   the same number of stocks (group size = number of eligible stocks divided by
   5, rounded down). If fewer than 100 stocks are eligible, hold no positions
   (our choice).
6. Go long the top group (highest momentum) with equal weights adding to +100%
   of NAV, and short the bottom group (lowest momentum) with equal weights
   adding to -100% of NAV. All other stocks have zero weight.

Implementation notes
* A month-end close is the close on the last session of a calendar month in the
  window. A stock with no price on that session has no month-end close (an
  earlier close is not substituted).
* The decision date's row is the current month-end. (At the engine's one forced
  initial decision, which is not a month-end, the latest close stands in for it.)
* The index members are the columns of ``prices``.
* Ties in the signal are broken by ticker name (alphabetical order, then a
  stable sort on the signal).
* lookback = 500 sessions, enough to contain 24 month-ends. With fewer than 24
  month-ends in the window, no positions are held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY_MONTHS = 24
FORMATION_MONTHS = 12
SKIP_MONTHS = 1
GROUPS = 5
MIN_ELIGIBLE = 100
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        if len(month_end) < HISTORY_MONTHS:
            return {}

        history = month_end.iloc[-HISTORY_MONTHS:]
        eligible = history.columns[history.notna().all(axis=0)]

        recent = history[eligible].iloc[-1 - SKIP_MONTHS]
        past = history[eligible].iloc[-1 - FORMATION_MONTHS]
        signal = recent / past - 1.0
        signal = signal[np.isfinite(signal)]
        if len(signal) < MIN_ELIGIBLE:
            return {}

        ranked = signal.sort_index().sort_values(kind="stable")
        size = len(ranked) // GROUPS
        weight = LEG_GROSS / size

        target = {ticker: -weight for ticker in ranked.index[:size]}
        target.update({ticker: weight for ticker in ranked.index[-size:]})
        return target
