"""Intraday noise-area momentum on QQQ and SPY.

Paper: Badr, K. (2026), "Do Profitable Backtests Survive? Evidence from 325
Futures Strategy Variants Across Ten Markets", Zenodo (working paper).
doi:10.5281/zenodo.25633414

Rules (meta.json "rules"):
1. Each of QQQ and SPY is handled separately, with a position of +50% of NAV
   (long), -50% (short) or 0. Data are 30-minute regular-hours bars.
2. Decision times (US Eastern) are 10:00, 10:30, 11:00, 11:30, 12:00, 12:30,
   13:00, 13:30, 14:00, 14:30, 15:00, 15:30 and one minute before the close.
3. At a decision time k from 10:00 to 15:30, let O be today's opening price
   (open of the 09:30 bar), C_prev the last close of the previous session, and P
   the close of the 30-minute bar that has just finished at k.
4. Noise width sigma_k: for each of the 14 most recent earlier sessions that have
   a bar ending at time k, take the absolute value of (close of that bar / that
   session's open - 1). sigma_k is the simple average of these 14 values. If fewer
   than 14 such sessions are available, hold no position in that ETF.
5. Upper boundary UB = max(O, C_prev) x (1 + sigma_k). Lower boundary
   LB = min(O, C_prev) x (1 - sigma_k).
6. VWAP is today's volume-weighted average price from the 09:30 bar up to time k,
   using (high + low + close) / 3 of each 30-minute bar weighted by its volume.
7. Target at time k: long (+50%) if P > max(UB, VWAP); short (-50%) if
   P < min(LB, VWAP); otherwise flat (0). This one test gives the entries, the
   trailing exit and direct reversals.
8. If the target direction is the same as the position already held, make no
   trade in that ETF (do not rebalance back to 50%).
9. At one minute before the close, close all positions. Nothing is held overnight.
10. Capital not in a position stays in cash.

Implementation notes
* Bars are indexed by their END time, so the "09:30 bar" is the one ending 10:00.
* The "close-1" decision is the only one whose minute is 59 (15:59, or 12:59 on
  early-close days).
* On early-close days a scheduled time at or after 13:00 also targets flat, so
  the flat instruction takes priority. These days are identified from the
  published NYSE calendar: 3 July and 24 December (Monday to Thursday) and the
  Friday after Thanksgiving.
* Half days have no bar ending after 13:00, so they are skipped when collecting
  the 14 values for later times.
* If the opening bar, the bar ending at k or the previous close is missing, or
  today's cumulative volume is zero, the target is flat. All comparisons are
  strict.
* lookback = 300 bars (about 23 sessions) covers 14 earlier sessions plus any
  half days.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

NOISE_SESSIONS = 14
POSITION = 0.50
FIRST_BAR_END_HOUR = 10
EARLY_CLOSE_HOUR = 13
CLOSE_DECISION_MINUTE = 59


def _is_early_close(day: pd.Timestamp) -> bool:
    if (day.month, day.day) in ((7, 3), (12, 24)):
        return day.day_of_week <= 3
    return day.month == 11 and day.day_of_week == 4 and 23 <= day.day <= 29


def _direction(bars: pd.DataFrame, stamp: pd.Timestamp) -> int:
    """Target direction at ``stamp``: 1 long, -1 short, 0 flat."""
    days = bars.index.normalize()
    session = stamp.normalize()

    first = bars[(bars.index.hour == FIRST_BAR_END_HOUR) & (bars.index.minute == 0)]
    opens = pd.Series(first["open"].to_numpy(), index=first.index.normalize())
    if stamp not in bars.index or session not in opens.index:
        return 0

    same_time = bars[
        (bars.index.hour == stamp.hour)
        & (bars.index.minute == stamp.minute)
        & (days < session)
    ]
    session_opens = opens.reindex(same_time.index.normalize())
    moves = pd.Series(same_time["close"].to_numpy() / session_opens.to_numpy() - 1.0)
    moves = moves.abs().dropna()
    if len(moves) < NOISE_SESSIONS:
        return 0
    sigma = float(moves.iloc[-NOISE_SESSIONS:].mean())

    previous = bars.loc[days < session, "close"]
    day_open = float(opens.loc[session])
    if previous.empty or pd.isna(day_open):
        return 0
    prev_close = float(previous.iloc[-1])

    current = bars[(days == session) & (bars.index <= stamp)]
    volume = float(current["volume"].sum())
    if not volume > 0.0:
        return 0
    typical = (current["high"] + current["low"] + current["close"]) / 3.0
    vwap = float((typical * current["volume"]).sum()) / volume

    price = float(bars.loc[stamp, "close"])
    upper = max(day_open, prev_close) * (1.0 + sigma)
    lower = min(day_open, prev_close) * (1.0 - sigma)
    if price > max(upper, vwap):
        return 1
    if price < min(lower, vwap):
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = ["QQQ", "SPY"]
    rebalance = "I"
    decision_times = [
        "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
        "13:30", "14:00", "14:30", "15:00", "15:30", "close-1",
    ]
    bar = "30Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        stamp = ctx.time
        flatten = (
            ctx.is_close
            or stamp.minute == CLOSE_DECISION_MINUTE
            or (_is_early_close(stamp) and stamp.hour >= EARLY_CLOSE_HOUR)
        )

        orders: dict[str, float | None] = {}
        for ticker in self.universe:
            target = 0
            if not flatten:
                bars = pd.DataFrame(
                    {name: prices[name][ticker] for name in self.fields}
                ).dropna()
                target = _direction(bars, stamp)

            held = ctx.holdings.get(ticker, 0.0)
            held_direction = int(held > 0.0) - int(held < 0.0)
            orders[ticker] = None if target == held_direction else POSITION * target

        if all(weight is None for weight in orders.values()):
            return None
        return orders
