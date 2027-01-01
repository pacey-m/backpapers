"""False-breakout fading of dormant levels (S&P 500, gold, oil).

Paper: Krol, O. (2026), "Steretic Logic as a Risk Filter for Trend-Following
Trading Systems: Gains over Classical Rules and Limits of the Theory", Zenodo.
doi:10.5281/zenodo.24969583

Rules (meta.json "rules"):
1. For each ETF, on each session after the close, build the daily bar (high,
   low, close) from regular-hours data. The prior high H is the highest daily
   high of the 20 sessions before today, and the prior low L is the lowest daily
   low of those sessions.
2. Short signal: today's high is above H and today's close is below H. Long
   signal (mirror image): today's low is below L and today's close is above L.
   If both occur on the same day, take no trade (our choice).
3. Dormant-level filter: accept a short signal only if the bar that set H is at
   least 10 sessions before today, and a long signal only if the bar that set L
   is at least 10 sessions before today. If the extreme value occurs more than
   once in the window, use its most recent occurrence (our choice).
4. Entry: decide at the close of the signal day, so the order fills at the next
   session's open (our choice). Hold at most one position per ETF and ignore new
   signals for an ETF while its position is open (our choice).
5. Stop: for a short, the high of the signal day; for a long, the low of the
   signal day, with no extra buffer (our choice). The stop stays fixed for the
   life of the trade.
6. Target: 2R from the entry price, where R is the distance between the entry
   price and the stop. For a short the target is entry minus 2R, and for a long
   it is entry plus 2R.
7. Check stops and targets every 15 minutes from 09:45 to 15:45 US Eastern and
   at the close (our choice). Exit the whole position when the latest price is
   at or beyond the stop or the target. There is no time-based or other exit
   (our choice).
8. Size each trade to risk 1% of NAV: absolute weight = 0.01 divided by
   (distance from the signal-day close to the stop, as a fraction of that
   close). If the sum of absolute weights would exceed 2, scale down the new
   positions to fit and leave open ones unchanged (our choice). Keep the weight
   set at entry until exit. Unused capital stays in cash.

Implementation notes
* Daily bars are built from 15-minute bars. The latest price in an exit check is
  the close of the latest 15-minute bar.
* The stop is recomputed on each check from the bars of the session before the
  entry date (the signal day). R and the target use ctx.entry_price.
* If the entry fill is already at or beyond the stop (R <= 0), the position is
  closed at the first check.
* lookback is about a year of 15-minute bars so that the signal day of a
  long-running trade stays visible. If a trade ever outlasted the window, its
  stop could not be recovered and it would be kept (no exit is invented).
* A position that exits at the close can be replaced by an opposite-side signal
  found at that close. A same-side signal at that close is skipped: the engine
  would treat it as a resize of the old position and keep its entry.
* A position that exited earlier in the day can be replaced by either signal at
  that day's close.
* A signal with a zero or negative close-to-stop distance is skipped.
* The gross cap counts the current (drifted) weights of positions staying open.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LEVEL_SESSIONS = 20
MIN_LEVEL_AGE = 10
TARGET_R = 2.0
RISK_PER_TRADE = 0.01
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-9
BARS_PER_SESSION = 26
SIGNAL_BARS = BARS_PER_SESSION * (LEVEL_SESSIONS + 3)
LOOKBACK_BARS = BARS_PER_SESSION * 254
# 09:45, 10:00, ..., 15:45 (minutes after midnight), then the close.
CHECK_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(585, 946, 15)] + ["close"]


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD", "USO"]
    rebalance = "I"
    decision_times = CHECK_TIMES
    bar = "15Min"
    fields = ["high", "low", "close"]
    lookback = LOOKBACK_BARS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        targets: dict[str, float | None] = {t: None for t in self.universe}
        changed = False

        for ticker in self.universe:
            if ticker in ctx.holdings and self._exit_due(ticker, prices, ctx):
                targets[ticker] = 0.0
                changed = True

        if ctx.is_close:
            recent = prices.iloc[-SIGNAL_BARS:]
            new: dict[str, float] = {}
            for ticker in self.universe:
                weight = self._signal_weight(ticker, recent)
                if weight is None:
                    continue
                held = ctx.holdings.get(ticker)
                if held is not None:
                    if targets[ticker] is None:  # position stays open
                        continue
                    if held * weight > 0:  # same-side replacement
                        continue
                new[ticker] = weight

            used = sum(abs(w) for t, w in ctx.holdings.items() if targets[t] is None)
            wanted = sum(abs(w) for w in new.values())
            room = max(MAX_GROSS - used - ROUNDING_MARGIN, 0.0)
            scale = min(1.0, room / wanted) if wanted > 0 else 0.0
            if scale > 0:
                for ticker, weight in new.items():
                    targets[ticker] = float(weight * scale)
                    changed = True

        return targets if changed else None

    def _exit_due(self, ticker: str, prices: pd.DataFrame, ctx: Context) -> bool:
        """True if the latest price is at or beyond the stop or the target."""
        side = 1.0 if ctx.holdings[ticker] > 0 else -1.0
        index = prices.index

        # Bars [start:end] are the signal day: the session before the entry date.
        end = int(index.searchsorted(ctx.entry_date[ticker].normalize()))
        if end == 0:
            return False
        start = int(index.searchsorted(index[end - 1].normalize()))
        if start == 0:  # signal day possibly cut off by the window
            return False

        if side > 0:
            stop = float(prices["low"][ticker].iloc[start:end].min())
        else:
            stop = float(prices["high"][ticker].iloc[start:end].max())

        since_entry = prices["close"][ticker].iloc[end:].dropna()
        if since_entry.empty:
            return False
        price = float(since_entry.iloc[-1])

        entry = float(ctx.entry_price[ticker])
        risk = side * (entry - stop)
        if risk <= 0.0:
            return True
        target = entry + side * TARGET_R * risk
        return side * (price - stop) <= 0.0 or side * (price - target) >= 0.0

    def _signal_weight(self, ticker: str, bars: pd.DataFrame) -> float | None:
        """Signed, uncapped weight for a signal at today's close, else None."""
        day = bars.index.normalize()
        highs = bars["high"][ticker].groupby(day).max().to_numpy()
        lows = bars["low"][ticker].groupby(day).min().to_numpy()
        closes = bars["close"][ticker].groupby(day).last().to_numpy()
        if len(closes) < LEVEL_SESSIONS + 1:
            return None

        prior_highs = highs[-(LEVEL_SESSIONS + 1):-1]
        prior_lows = lows[-(LEVEL_SESSIONS + 1):-1]
        level_high = prior_highs.max()
        level_low = prior_lows.min()
        close = float(closes[-1])

        short_signal = bool(highs[-1] > level_high and close < level_high)
        long_signal = bool(lows[-1] < level_low and close > level_low)
        if short_signal == long_signal:  # neither, or both on the same day
            return None

        if short_signal:
            side = -1.0
            set_at = np.flatnonzero(prior_highs == level_high)[-1]
            distance = float(highs[-1]) - close
        else:
            side = 1.0
            set_at = np.flatnonzero(prior_lows == level_low)[-1]
            distance = close - float(lows[-1])

        age = LEVEL_SESSIONS - int(set_at)  # yesterday is 1 session before today
        if age < MIN_LEVEL_AGE or not distance > 0.0:
            return None
        return side * RISK_PER_TRADE / (distance / close)
