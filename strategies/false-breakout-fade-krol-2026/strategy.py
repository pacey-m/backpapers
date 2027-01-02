"""False-breakout fade of dormant 20-day extremes (S&P 500, gold, WTI oil futures).

Paper: Krol, O. (2026), "Steretic Logic as a Risk Filter for Trend-Following
Trading Systems: Gains over Classical Rules and Limits of the Theory", Zenodo.
doi:10.5281/zenodo.24969583

Rules (meta.json "rules"):
1. Trade three markets independently, each long, short or flat: ES=F, GC=F and
   CL=F. Decide every day at the close, using daily high, low and close. Each
   market holds at most one trade at a time.
2. Short setup on day t: let H20 be the highest daily high of the 20 sessions
   before t (t excluded). The day's high is above H20 but the close is at or
   below H20. Long setup is the mirror image: let L20 be the lowest daily low of
   the 20 sessions before t; the day's low is below L20 but the close is at or
   above L20. If both setups occur on the same day, take neither (our choice).
3. Dormant-level filter: take a setup only if the broken level is at least 10
   sessions old. For a short, the most recent session among the prior 20 whose
   high equals H20 must be at day t-10 or earlier; for a long, apply the same
   test to L20 (counting in sessions and using the most recent occurrence are
   our choices).
4. Stop and target, fixed at the signal: a short has its stop at the high of day
   t and a long at the low of day t (no extra buffer, our choice). The risk R is
   the distance between the close of day t and the stop (reference price is our
   choice). The target is 2R from the close of day t in the trade's direction:
   close minus 2R for a short, close plus 2R for a long.
5. Position size: risk 1% of NAV per trade, so the absolute weight is 0.01
   divided by (R / close of day t), capped at 2/3 of NAV per market (our choice,
   to keep gross exposure within 2). The weight is negative for a short and
   positive for a long, is ordered at the close of day t, filled at the next
   session's close, and is not changed while the trade is open.
6. Exit: from the first session after the signal day, close a short when a day's
   high reaches the stop or a day's low reaches the target; close a long when a
   day's low reaches the stop or a day's high reaches the target. The market
   goes flat at the next session's close. There is no time limit (our choice).
7. While a trade is open, ignore new setups in that market. Do not open a new
   trade in a market on the day its exit is triggered (our choice). Capital not
   used by open trades stays in cash.

Implementation notes
* Each market counts sessions on its own rows with a high, low and close.
* No state is kept. The signal day of an open trade is the session before its
  entry (fill) date; stop, target and weight are recomputed from that day on the
  current back-adjusted history, which scales all three prices alike.
* ``expanding = True`` because a trade has no time limit, so its signal day must
  stay in the window however long it is open.
* Stops and targets are only detected from the daily high and low (the fill day
  included); the exit fills at the next session's close, not at the level.
* When no market opens or closes, nothing is traded (None). When one does, the
  other open trades are sent their original entry weight, so gross exposure
  stays within 3 x 2/3 = 2.
* "Both setups on the same day" refers to the setups of rule 2, before the
  dormant-level filter.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BREAKOUT_WINDOW = 20
MIN_LEVEL_AGE = 10
TARGET_R = 2.0
RISK_PER_TRADE = 0.01
MAX_WEIGHT = 2.0 / 3.0


def _trade_weight(direction: float, close: float, stop: float) -> float:
    """Signed weight that loses RISK_PER_TRADE of NAV between ``close`` and ``stop``."""
    if close <= 0.0:
        return 0.0
    distance = abs(close - stop) / close
    if distance <= 0.0:
        return 0.0
    return float(direction * min(RISK_PER_TRADE / distance, MAX_WEIGHT))


def _new_trade(bars: pd.DataFrame, date: pd.Timestamp) -> float:
    """Weight of a trade signalled on ``date``, or 0.0 if there is none."""
    if len(bars) < BREAKOUT_WINDOW + 1 or bars.index[-1] != date:
        return 0.0
    recent = bars.iloc[-(BREAKOUT_WINDOW + 1):]
    high = recent["high"].to_numpy()
    low = recent["low"].to_numpy()
    close = float(recent["close"].iloc[-1])

    h20 = high[:-1].max()
    l20 = low[:-1].min()
    short_setup = bool(high[-1] > h20 and close <= h20)
    long_setup = bool(low[-1] < l20 and close >= l20)
    if short_setup == long_setup:  # neither, or both on the same day
        return 0.0

    if short_setup:
        direction, stop, at_level = -1.0, float(high[-1]), high[:-1] == h20
    else:
        direction, stop, at_level = 1.0, float(low[-1]), low[:-1] == l20

    # Position 0 of the prior window is t-20 and position 19 is t-1.
    age = BREAKOUT_WINDOW - int(np.flatnonzero(at_level)[-1])
    if age < MIN_LEVEL_AGE:
        return 0.0
    return _trade_weight(direction, close, stop)


def _open_trade(bars: pd.DataFrame, entry_date: pd.Timestamp, held: float) -> float | None:
    """0.0 if the open trade has touched its stop or target, else its entry weight."""
    signal = int(bars.index.searchsorted(entry_date)) - 1  # last session before the fill
    if signal < 0:
        return None
    high = bars["high"].to_numpy()
    low = bars["low"].to_numpy()
    close = float(bars["close"].iloc[signal])

    direction = 1.0 if held > 0.0 else -1.0
    stop = float(low[signal] if direction > 0.0 else high[signal])
    risk = abs(close - stop)
    target = close + direction * TARGET_R * risk

    later_high = high[signal + 1:]
    later_low = low[signal + 1:]
    if direction > 0.0:
        touched = bool((later_low <= stop).any() or (later_high >= target).any())
    else:
        touched = bool((later_high >= stop).any() or (later_low <= target).any())
    return 0.0 if touched else _trade_weight(direction, close, stop)


class Strategy(BaseStrategy):
    universe = ["ES=F", "GC=F", "CL=F"]
    rebalance = "D"
    lookback = BREAKOUT_WINDOW + 1
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        targets: dict[str, float | None] = {}
        changed = False
        for ticker in self.universe:
            bars = pd.DataFrame(
                {
                    "high": ctx.bars["high"][ticker],
                    "low": ctx.bars["low"][ticker],
                    "close": prices[ticker],
                }
            ).dropna()
            held = ctx.holdings.get(ticker, 0.0)
            if held != 0.0:
                target = _open_trade(bars, ctx.entry_date[ticker], held)
                changed = changed or target == 0.0
            else:
                target = _new_trade(bars, ctx.date)
                changed = changed or target != 0.0
            targets[ticker] = target
        return targets if changed else None
