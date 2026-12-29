"""Volatility-managed stock momentum with a two-year bear-market switch.

Paper: Mthembu, S. (2026), "Six Remixed Anomalies, One Frozen Test:
Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the
Month Does Not", Zenodo. doi:10.5281/zenodo.24629009

Rules (meta.json "rules"):
1. At the last session of each month, decide using closes up to and including
   that day; the trades execute at the next session's close, which gives the
   paper's one-day gap between data and trade.
2. Rebuild the momentum portfolio from the S&P 500 members of that day. Score
   each stock by its month-end close one month ago divided by its month-end close
   12 months ago, minus 1 (the latest month is skipped). Winners are the top 30%
   of scores and losers the bottom 30%, equal-weighted within each side (our
   choice, standing in for the Fama-French momentum factor).
3. Build the portfolio's daily return history for the last 126 sessions. On each
   session it is the average daily return of the winners minus the average daily
   return of the losers, with both groups formed by the same score and cutoffs at
   the last month-end before that session (our choice of construction).
4. Estimate annualised volatility as the square root of 252 times the mean
   squared daily return of that history over the 126 sessions (our choice of
   formula).
5. Bear switch: compute SPY's return from its month-end close 24 months ago to
   the current month-end close. If it is negative, hold no positions at all until
   the next month-end.
6. Otherwise set the factor exposure L = 0.12 / volatility (a 12% annual
   volatility target), capped at 2.
7. Hold half of that exposure, so that gross exposure stays within 2: the winners
   together get +L/2 of NAV and the losers together get -L/2, equally split
   within each group. SPY's weight is always 0 and the remaining capital stays in
   cash.
8. Positions are changed only at month-ends. In the paper's 2000-2026 holdout the
   strategy was out of the market about a fifth of the time.

Implementation notes
* A month-end close is the close on the last session of a calendar month in the
  window; the decision date counts as the current month-end m. (On the engine's
  forced initial decision, which need not be a month-end, the latest close stands
  in for it.) Missing prices are not forward-filled.
* The score at month-end m is P(m-1) / P(m-12) - 1. A stock is eligible if it has
  prices at m-12, m-1 and m. Each group holds floor(30% of eligible stocks); ties
  are ordered by ticker.
* Rule 3's groups are formed from today's member columns, using only prices up to
  each formation month-end. They apply from the following session through the
  next month-end. Missing daily returns are ignored in the group averages.
* Nothing is held if there are fewer than 126 factor returns, less than 24 months
  of SPY history (see the next note), or zero volatility.
* Deviation from rule 5: lookback is 502 sessions, the most the index price
  history allows, while the month-end close 24 months ago can need a few more
  rows. When it is just before the window, the oldest close in the window (in the
  first days of the following month) stands in for it. If the window starts
  later than that, nothing is held.
* Rule 8 is met by rebalance = "M"; its holdout statistic is not a trading rule.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
FORMATION_MONTHS = 12
SKIP_MONTHS = 1
BEAR_MONTHS = 24
STAND_IN_LAST_DAY = 10    # latest day of the month for a stand-in start close
GROUP_TENTHS = 3          # top and bottom 30%
VOL_WINDOW = 126
ANNUAL_SESSIONS = 252
TARGET_VOL = 0.12
MAX_EXPOSURE = 2.0
ROUNDING_GUARD = 1.0 - 1e-9   # keeps summed gross exposure from rounding above 2


def _market_return(market: pd.Series) -> float | None:
    """Return since the month-end 24 months ago, or None without enough history."""
    periods = market.index.to_period("M")
    base_month = periods[-1] - BEAR_MONTHS
    up_to_base = market[periods <= base_month]
    if not up_to_base.empty:
        start = up_to_base.iloc[-1]
    elif periods[0] == base_month + 1 and market.index[0].day <= STAND_IN_LAST_DAY:
        start = market.iloc[0]
    else:
        return None
    return float(market.iloc[-1] / start - 1.0)


def _form_groups(month_rows: pd.DataFrame, m: int) -> tuple[list[str], list[str]] | None:
    """(winners, losers) formed at month-end row ``m``, or None if not possible."""
    if m < FORMATION_MONTHS:
        return None
    start = month_rows.iloc[m - FORMATION_MONTHS]
    end = month_rows.iloc[m - SKIP_MONTHS]
    current = month_rows.iloc[m]
    eligible = start.notna() & end.notna() & current.notna()
    score = end[eligible] / start[eligible] - 1.0
    score = score[np.isfinite(score)]
    count = len(score) * GROUP_TENTHS // 10
    if count < 1:
        return None
    ranked = score.sort_index().sort_values(kind="stable")
    return list(ranked.index[-count:]), list(ranked.index[:count])


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 502

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in prices.columns}

        market_return = _market_return(prices[MARKET])
        if market_return is None or not math.isfinite(market_return) or market_return < 0.0:
            return flat

        periods = prices.index.to_period("M")
        month_rows = prices[~periods.duplicated(keep="last")]
        members = [ticker for ticker in prices.columns if ticker != MARKET]
        stocks = prices[members]
        stock_months = month_rows[members]
        current_groups = _form_groups(stock_months, len(stock_months) - 1)
        if current_groups is None:
            return flat

        recent = (stocks / stocks.shift(1) - 1.0).iloc[-VOL_WINDOW:]
        month_dates = stock_months.index
        pieces = []
        for m in range(len(stock_months) - 2, -1, -1):
            if month_dates[m + 1] < recent.index[0]:
                break
            groups = _form_groups(stock_months, m)
            if groups is None:
                return flat
            winners, losers = groups
            in_month = (recent.index > month_dates[m]) & (recent.index <= month_dates[m + 1])
            held = recent.loc[in_month]
            pieces.append(held[winners].mean(axis=1) - held[losers].mean(axis=1))

        history = pd.concat(pieces).dropna()
        if len(history) < VOL_WINDOW:
            return flat
        volatility = math.sqrt(ANNUAL_SESSIONS * float((history ** 2).mean()))
        if not math.isfinite(volatility) or volatility <= 0.0:
            return flat

        exposure = min(TARGET_VOL / volatility, MAX_EXPOSURE)
        side = 0.5 * exposure * ROUNDING_GUARD
        winners, losers = current_groups
        targets = dict(flat)
        for ticker in winners:
            targets[ticker] = float(side / len(winners))
        for ticker in losers:
            targets[ticker] = float(-side / len(losers))
        return targets
