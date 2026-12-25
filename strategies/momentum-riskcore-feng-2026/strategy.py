"""Weekly top-10 stock momentum with stops and a daily loss breaker.

Paper: Feng, Y., Dai, J., Pan, L., Lau, N., Xu, J. and Liu, Y. (2026), "Governed
Self-Evolution for Autonomous Investing: A Multi-Agent LLM System with an
Invariant Core". arXiv:2610.30557

Rules (meta.json "rules"):
1. Run on every session t. The rebalance session R is the most recent session on
   or before t whose ISO calendar week differs from that of the session before it
   (the first session of the week).
2. At R, take the S&P 500 members on the decision date that have closes for all
   of the last 127 sessions up to R. Momentum score = close five sessions before
   R divided by close 126 sessions before R, minus 1.
3. Select the ten stocks with the highest score (ties broken alphabetically by
   ticker). Each selected stock gets a target weight of 9% of NAV, for at most
   90% invested; the rest stays in cash. There are no short positions.
4. For each selected stock, the range estimate is 1.5 times the mean absolute
   close-to-close price change over the 14 sessions ending at R (a close-only
   stand-in for the 14-day average true range).
5. The stock's reference entry price for the week is its close on the first
   session after R (the session on which the weekly order fills). Its stop level
   is that price minus two range estimates, that is minus 3 times the mean
   absolute daily change. The reference price and stop are reset every week, also
   for stocks carried over from the previous week.
6. A stock is stopped out if any close after the reference session, up to and
   including t, is below its stop level. Its target weight is then 0 until the
   next rebalance session, and its slot is not refilled.
7. Circuit breaker: on each session t, take the names that were in the
   stop-adjusted target list as of session t-2 (the positions held over day t),
   without regard to any earlier breaker trigger. If 0.09 times the sum of their
   close-to-close returns on day t is -3% or lower, set every target weight to 0
   on session t.
8. On the next session without a trigger, return to the current stop-adjusted
   target list (this week's selection minus stopped names), so the portfolio is
   re-entered after about one day out.
9. If a selected stock is no longer among the index members supplied on session
   t, its weight is 0.

Implementation notes
* Everything is recomputed from the price window on each call; no state is kept.
* The selection for a past R (this week's, or the one in force at t-2) is ranked
  among the columns supplied on the current call, using data up to R only. A
  stock that has left the index is therefore never held (rule 9), and because the
  members on R are not available later, the next-ranked current member takes its
  place in the ranking.
* The full target vector is returned on every session, so held positions are
  reset to 9% daily. An empty dict means all cash.
* Stops are close-based: signals are checked on daily closes only. No stop can
  apply on R or on the session after it (the reference session).
* If fewer than ten stocks are eligible, those available are held at 9% each.
* lookback = 140 sessions covers the 127 sessions needed at the R in force at
  t-2, which is at most a few sessions before t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TOP_N = 10
SLICE = 0.09
MOM_LONG = 126
MOM_SKIP = 5
RANGE_WINDOW = 14
RANGE_MULT = 1.5
STOP_RANGES = 2.0
BREAKER_LOSS = -0.03
BREAKER_LAG = 2


def week_start_positions(index: pd.DatetimeIndex) -> np.ndarray:
    """Row positions of sessions whose ISO week differs from the previous row's."""
    iso = index.isocalendar()
    key = iso["year"].to_numpy(dtype=int) * 100 + iso["week"].to_numpy(dtype=int)
    return np.flatnonzero(key[1:] != key[:-1]) + 1


def target_names(prices: pd.DataFrame, starts: np.ndarray, end: int) -> list[str]:
    """Stop-adjusted target list as of row ``end``, using no later rows."""
    past_starts = starts[starts <= end]
    if len(past_starts) == 0:
        return []
    r = int(past_starts[-1])
    if r < MOM_LONG:
        return []

    history = prices.iloc[r - MOM_LONG : r + 1]
    eligible = history.columns[history.notna().all().to_numpy()]
    if len(eligible) == 0:
        return []
    history = history[eligible]
    score = history.iloc[-1 - MOM_SKIP] / history.iloc[0] - 1.0
    ranked = score.sort_index().sort_values(ascending=False, kind="stable")
    selected = list(ranked.index[:TOP_N])

    # The reference price is the close of r + 1; stops apply from r + 2.
    if end < r + 2:
        return selected
    changes = history[selected].iloc[-(RANGE_WINDOW + 1) :].diff().iloc[1:].abs()
    range_estimate = RANGE_MULT * changes.mean()
    reference = prices[selected].iloc[r + 1]
    stop = reference - STOP_RANGES * range_estimate
    stopped = prices[selected].iloc[r + 2 : end + 1].lt(stop, axis=1).any()
    return [name for name in selected if not stopped[name]]


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 140

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        starts = week_start_positions(prices.index)
        today = len(prices) - 1

        # Circuit breaker on the positions held over day t (the list as of t-2).
        if today >= BREAKER_LAG:
            held = target_names(prices, starts, today - BREAKER_LAG)
            if held:
                day_return = prices[held].iloc[today] / prices[held].iloc[today - 1] - 1.0
                if SLICE * float(day_return.sum()) <= BREAKER_LOSS:
                    return {}

        return {name: SLICE for name in target_names(prices, starts, today)}
