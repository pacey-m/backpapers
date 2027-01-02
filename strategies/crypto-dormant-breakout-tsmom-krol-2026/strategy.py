"""Momentum plus dormancy-filtered turtle breakouts (Bitcoin and Ether).

Paper: Krol, O. (2026), "Steretic Logic as a Risk Filter for Trend-Following
Trading Systems: Gains over Classical Rules and Limits of the Theory", Zenodo.
doi:10.5281/zenodo.24969583

Rules (meta.json "rules"):
1. Trade BTC-USD and ETH-USD on daily bars of the 24/7 crypto calendar. Each
   coin has two separate positions, a momentum position and a breakout
   position, and its target weight is their sum. All signals use data up to the
   day's close and trade at the next session's close.
2. Momentum signal: on the last calendar day of each month (our choice of
   monthly evaluation), be long a coin if its close is above its month-end close
   12 months earlier, and short otherwise. Hold that position until the next
   month-end. A coin with no month-end close 12 months back has no momentum
   position.
3. Momentum size (our choice of formula): the absolute weight is
   0.01 x close / (2 x N), with close and N (the 20-day average true range)
   taken at the month-end. This sizes the position inversely to volatility and
   leaves it fixed until the next month-end.
4. Volatility measures: true range is the largest of high minus low,
   |high minus previous close| and |low minus previous close|. ATR20 and ATR100
   are simple averages (our choice) of true range over 20 and 100 days, and N
   is ATR20.
5. Breakout entry, only when the coin has no open breakout position: go long if
   the day's close is above the highest high of the previous 55 days, and short
   if it is below the lowest low of the previous 55 days (use of the close
   against highs and lows, and trading both sides, are our choice).
6. Dormancy filter: take a breakout only if ATR20 / ATR100, measured at the
   close of the day before the breakout day, is 0.8 or lower. Otherwise ignore
   that breakout.
7. Breakout size: the absolute weight is 0.01 x close / (2 x N), with close and
   N taken on the signal day, so that a move to the stop loses about 1% of
   capital. It stays fixed for the life of the trade, with one unit per coin and
   no pyramiding (our choice).
8. Stop: the stop lies 2N (N from the signal day) below the entry price for a
   long and above it for a short, where the entry price is the close at which
   the trade fills. Exit the breakout position when a daily close is at or
   beyond the stop (checking on closes is our choice).
9. Channel exit: close a long breakout position when the close is below the
   lowest low of the previous 20 days, and a short one when the close is above
   the highest high of the previous 20 days. A new entry is possible from the
   following day (our choice).
10. Add the momentum and breakout weights for each coin (running both books at
    full size is our choice). If the sum of absolute weights across the two
    coins exceeds 2, scale all weights down proportionally. The rest of the
    capital stays in cash. Send new targets only on days when a momentum or
    breakout position changes; otherwise make no change.

Implementation notes
* Both books are rebuilt on every call by replaying the rules day by day from
  the first row of the expanding window, so no state is kept between calls. The
  engine's entry date and price are not used, because a net weight mixes two
  books.
* The expanding window starts on the first day on which both coins are priced
  (ETH-USD: 2017-11-09), so earlier BTC-USD history is not seen and both coins
  have their first momentum signal at 2018-11-30. lookback = 400 days covers a
  month-end close 12 months back at the first decision.
* The breakout entry price is the close of the day after the signal (the fill).
  Stop and channel exits are checked from that day on, on daily closes only.
* A momentum position "changes" when its weight changes, which includes the
  re-sizing at a month-end.
* If nothing is held (the engine's first decision), the current targets are sent
  even if no book changed on that day, so that the portfolio matches the books.
* The gross cap applies to the summed weights only, not to the stored books.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_YEARS_BACK = 1
ATR_SHORT = 20
ATR_LONG = 100
ENTRY_CHANNEL = 55
EXIT_CHANNEL = 20
MAX_DORMANCY_RATIO = 0.8
RISK_PER_TRADE = 0.01
STOP_N = 2.0
MAX_GROSS = 2.0


def unit_weight(close: float, n: float) -> float:
    """Absolute weight 0.01 x close / (2 x N); 0 while N is unknown or zero."""
    if not n > 0.0:
        return 0.0
    return RISK_PER_TRADE * close / (STOP_N * n)


def replay(close: pd.Series, high: pd.Series, low: pd.Series) -> tuple[float, bool]:
    """Replay both books of one coin; return (summed weight, changed on the last day)."""
    previous_close = close.shift(1)
    true_range = pd.Series(
        np.maximum(
            (high - low).to_numpy(),
            np.maximum((high - previous_close).abs().to_numpy(), (low - previous_close).abs().to_numpy()),
        ),
        index=close.index,
    )
    atr_short = true_range.rolling(ATR_SHORT).mean()
    atr_long = true_range.rolling(ATR_LONG).mean()

    closes = close.tolist()
    n_values = atr_short.tolist()
    dormancy = (atr_short / atr_long).shift(1).tolist()
    entry_high = high.rolling(ENTRY_CHANNEL).max().shift(1).tolist()
    entry_low = low.rolling(ENTRY_CHANNEL).min().shift(1).tolist()
    exit_high = high.rolling(EXIT_CHANNEL).max().shift(1).tolist()
    exit_low = low.rolling(EXIT_CHANNEL).min().shift(1).tolist()
    month_end = close.index.is_month_end.tolist()
    years = close.index.year.tolist()
    months = close.index.month.tolist()

    month_end_close: dict[tuple[int, int], float] = {}
    momentum = 0.0
    breakout = 0.0
    side = 0                  # breakout book: +1 long, -1 short, 0 flat
    signal_n = 0.0            # N on the breakout signal day
    stop: float | None = None  # set at the fill, the day after the signal
    changed = False

    for i, price in enumerate(closes):
        old_momentum, old_breakout = momentum, breakout

        if month_end[i]:
            month_end_close[(years[i], months[i])] = price
            past = month_end_close.get((years[i] - MOMENTUM_YEARS_BACK, months[i]))
            if past is None:
                momentum = 0.0
            else:
                direction = 1.0 if price > past else -1.0
                momentum = direction * unit_weight(price, n_values[i])

        if side != 0:
            if stop is None:
                stop = price - side * STOP_N * signal_n
            stop_hit = side * (price - stop) <= 0.0
            channel_exit = price < exit_low[i] if side > 0 else price > exit_high[i]
            if stop_hit or channel_exit:
                side = 0
                breakout = 0.0
        elif dormancy[i] <= MAX_DORMANCY_RATIO:  # False while the ratio is NaN
            direction_of_break = 1 if price > entry_high[i] else -1 if price < entry_low[i] else 0
            size = unit_weight(price, n_values[i])
            if direction_of_break != 0 and size > 0.0:
                side = direction_of_break
                breakout = side * size
                signal_n = n_values[i]
                stop = None

        changed = momentum != old_momentum or breakout != old_breakout

    return float(momentum + breakout), changed


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 400
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        targets: dict[str, float] = {}
        any_change = False
        for ticker in self.universe:
            bars = pd.DataFrame(
                {
                    "close": prices[ticker],
                    "high": ctx.bars["high"][ticker],
                    "low": ctx.bars["low"][ticker],
                }
            ).dropna()
            targets[ticker], changed = replay(bars["close"], bars["high"], bars["low"])
            any_change = any_change or changed

        if not any_change and ctx.holdings:
            return None

        gross = sum(abs(w) for w in targets.values())
        if gross > MAX_GROSS:
            targets = {t: w * MAX_GROSS / gross for t, w in targets.items()}
        return targets
