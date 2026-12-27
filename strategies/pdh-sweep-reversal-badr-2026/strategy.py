"""Previous-day high/low sweep reversal (intraday, SPY and QQQ).

Paper: Badr, K. (2026), "Do Profitable Backtests Survive? Evidence from 325
Futures Strategy Variants Across Ten Markets", Zenodo (working paper).
doi:10.5281/zenodo.25633414

Rules (meta.json "rules"):
1. Instruments are SPY and QQQ, each handled independently with the same rule.
   Use 15-minute bars of regular hours (09:30-16:00 US Eastern). Decisions are
   made at 09:45, 10:00 and every 15 minutes up to 15:30, and once more one
   minute before the close ('close-1'). Each order fills one minute after the
   decision.
2. For each ETF, PDH and PDL are the highest high and the lowest low of the
   previous session's regular-hours bars. Nothing is traded if there is no
   previous session.
3. Short signal: the first completed bar of the current session that closes
   below PDH, where that bar or an earlier bar of the same session had a high
   above PDH. A session that opens above PDH counts as having traded above it.
4. Long signal (mirror case): the first completed bar of the current session
   that closes above PDL, where that bar or an earlier bar of the same session
   had a low below PDL. A session that opens below PDL counts as having traded
   below it.
5. At most one trade per ETF per day: only the signal that appears first is
   taken. If the short and long signals first appear on the same bar, that ETF
   is not traded that day. Signals are acted on only for bars ending at or
   before 15:30; a first signal on a later bar is ignored.
6. Position size: a short signal sets that ETF's weight to -50% of NAV and a
   long signal to +50%. Without a position the weight is 0. Gross exposure is
   therefore at most 100%.
7. Stop for a short: the highest high of the session up to and including the
   signal bar. If any later completed bar has a high strictly above that level,
   set the weight to 0 at that bar's decision time.
8. Stop for a long: the lowest low of the session up to and including the
   signal bar. If any later completed bar has a low strictly below that level,
   set the weight to 0 at that bar's decision time.
9. There is no profit target and no re-entry after a stop. At 'close-1' every
   position is set to 0, so nothing is held overnight.
10. Both long and short positions are taken. The strategy is in cash overnight
    and, within the day, whenever an ETF has no open signal.

Implementation notes
* Stateless: at every decision the current session's completed bars are
  replayed to find the first signal, its stop level and any later breach.
* An opening price above PDH (below PDL) implies the first bar's high is above
  PDH (low is below PDL), so opening prices are not needed.
* A position is traded only when its direction (long, short, flat) differs from
  what is held. Otherwise it is kept (None), so it is never rebalanced.
* The 'close-1' decision is recognised by its minute (:59); all other decision
  times are on quarter hours.
* Early-close days (13:00) are July 3, December 24 and the Friday after
  Thanksgiving. A scheduled time at or after that close is ignored.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.50
FIRST_DECISION_MINUTE = 9 * 60 + 45
LAST_SIGNAL_MINUTE = 15 * 60 + 30
BAR_MINUTES = 15
CLOSE_DECISION_MINUTE = 59
EARLY_CLOSE_HOUR = 13


def _is_early_close(day: pd.Timestamp) -> bool:
    """True if the NYSE session on ``day`` closes at 13:00."""
    after_thanksgiving = day.month == 11 and day.day_of_week == 4 and 23 <= day.day <= 29
    return after_thanksgiving or (day.month, day.day) in ((7, 3), (12, 24))


def _target(bars: pd.DataFrame, now: pd.Timestamp) -> float:
    """Target weight of one ETF from its completed high/low/close bars."""
    days = bars.index.date
    today = now.date()
    session = bars[days == today]
    earlier = days[days < today]
    if session.empty or earlier.size == 0:
        return 0.0
    previous = bars[days == earlier[-1]]
    pdh = previous["high"].max()
    pdl = previous["low"].min()

    high = session["high"].to_numpy()
    low = session["low"].to_numpy()
    close = session["close"].to_numpy()
    bar_end = session.index.hour * 60 + session.index.minute
    in_time = np.asarray(bar_end <= LAST_SIGNAL_MINUTE)

    short = np.logical_or.accumulate(high > pdh) & (close < pdh) & in_time
    long = np.logical_or.accumulate(low < pdl) & (close > pdl) & in_time
    first_short = int(np.argmax(short)) if short.any() else len(close)
    first_long = int(np.argmax(long)) if long.any() else len(close)

    if first_short == first_long:  # neither fired, or both on the same bar
        return 0.0
    if first_short < first_long:
        stop = high[: first_short + 1].max()
        stopped = (high[first_short + 1:] > stop).any()
        return 0.0 if stopped else -WEIGHT
    stop = low[: first_long + 1].min()
    stopped = (low[first_long + 1:] < stop).any()
    return 0.0 if stopped else WEIGHT


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ"]
    rebalance = "I"
    bar = "15Min"
    fields = ["high", "low", "close"]
    lookback = 80  # covers the previous and the current session (26 bars each)
    decision_times = [
        f"{minute // 60:02d}:{minute % 60:02d}"
        for minute in range(FIRST_DECISION_MINUTE, LAST_SIGNAL_MINUTE + 1, BAR_MINUTES)
    ] + ["close-1"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time
        if now.minute == CLOSE_DECISION_MINUTE:
            return {ticker: 0.0 for ticker in self.universe}
        if _is_early_close(now) and now.hour >= EARLY_CLOSE_HOUR:
            return None

        orders: dict[str, float | None] = {}
        for ticker in self.universe:
            bars = pd.DataFrame({name: prices[name][ticker] for name in self.fields}).dropna()
            target = _target(bars, now)
            held = ctx.holdings.get(ticker, 0.0)
            orders[ticker] = None if np.sign(target) == np.sign(held) else target

        if all(order is None for order in orders.values()):
            return None
        return orders
