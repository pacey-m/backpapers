"""Five-minute opening-range breakout on the most active names (Stocks in Play).

Paper: Elangovan, S. (2026), "The Opening-Range Breakout on Stocks in Play: The
Edge Is Real, the Profits Are Not", Zenodo. doi:10.5281/zenodo.25454711

Rules (meta.json "rules"):
1. Every day, at 09:35 US Eastern, keep only the instruments whose day's opening
   price is above $5, whose average daily volume over the previous 14 sessions is
   at least 1,000,000 shares, and whose 14-session average true range (ATR) is
   above $0.50. The ATR is the simple mean of the daily true ranges of the
   previous 14 sessions, excluding today.
2. For each eligible instrument, relative volume is the volume of today's
   09:30-09:35 bar divided by the average volume of the 09:30-09:35 bar over the
   previous 14 sessions.
3. Keep instruments with relative volume of at least 1, rank them by relative
   volume and take the top 20 (fewer if fewer qualify).
4. Direction comes from the first five-minute candle: close above open allows
   only a long; below, only a short; equal (doji), no trade that day.
5. Entry imitates a stop order from 09:35: decide every five minutes from 09:40
   to 15:55. A selected long is entered when the high of any completed
   five-minute bar after 09:35 reaches or exceeds the first candle's high; a
   short when a bar's low reaches or falls below the first candle's low. The
   order fills one minute after the decision. Each instrument is traded at most
   once a day.
6. Size each position so that a stop-out loses 1% of NAV: absolute weight =
   0.01 x entry price / (0.10 x ATR), capped at 0.10 of NAV per position. The
   weight is not resized while the position is open.
7. Protective stop at 0.10 x ATR from the entry price (below for longs, above for
   shorts). At each later decision time, if a completed bar since entry has
   reached the stop (low at or below it for a long, high at or above it for a
   short), close the position. Do not re-enter that day.
8. Positions not stopped out are closed at the day's close: decide at one minute
   before the close so that the order fills at the close. No positions are held
   overnight and no new entries are made at that last decision.

Implementation notes
* Nothing is stored between calls: the selection is recomputed from the window.
  The 09:35 decision therefore places no order.
* Daily high, low, close and volume are built from the regular-hours 5-minute
  bars. An instrument missing any of them in the 14 previous sessions (15 for the
  previous close), any of the 14 previous opening bars, or today's opening bar is
  skipped.
* Ties in relative volume are broken alphabetically by ticker.
* An entry fires only when the bar ending at the decision time is the first to
  reach the trigger. An earlier trigger means the instrument was already traded.
* The entry price used for sizing is the latest close. The stop uses the engine's
  recorded entry price and only bars ending after the entry (those starting at or
  after the entry decision).
* A new entry is trimmed if drifted open positions leave less than its weight
  under the engine's gross limit of 2.
* "close-1" is the only decision off the five-minute grid. On 13:00 early-close
  days, a clock decision at or after 13:00 also only flattens.
* lookback = 16 sessions of 78 bars: today plus the 15 previous sessions that the
  14-session ATR needs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SESSIONS = 14
MIN_OPEN_PRICE = 5.0
MIN_AVG_VOLUME = 1_000_000.0
MIN_ATR = 0.50
MIN_RELATIVE_VOLUME = 1.0
TOP_N = 20
RISK_PER_TRADE = 0.01
STOP_ATR_FRACTION = 0.10
MAX_POSITION = 0.10
MAX_GROSS = 2.0
BAR_MINUTES = 5
BARS_PER_SESSION = 78
OPENING_BAR_END = pd.Timedelta(hours=9, minutes=35)
EARLY_CLOSE = pd.Timedelta(hours=13)

# 09:35, 09:40, ..., 15:55, then one minute before the close.
DECISION_TIMES = [
    f"{minute // 60:02d}:{minute % 60:02d}"
    for minute in range(9 * 60 + 35, 15 * 60 + 55 + 1, BAR_MINUTES)
] + ["close-1"]


def _is_early_close(day: pd.Timestamp) -> bool:
    """Scheduled 13:00 closes: day after Thanksgiving, 3 July and 24 December."""
    weekday = day.day_of_week
    after_thanksgiving = day.month == 11 and weekday == 4 and 23 <= day.day <= 29
    holiday_eve = weekday <= 3 and (day.month, day.day) in ((7, 3), (12, 24))
    return after_thanksgiving or holiday_eve


def _prior_stats(
    prices: pd.DataFrame, today: pd.Timestamp
) -> tuple[pd.Series, pd.Series, pd.Series] | None:
    """ATR, average daily volume and average opening-bar volume before today."""
    days = prices.index.normalize()
    before = int(days.searchsorted(today))
    first = np.flatnonzero(np.r_[True, days[1:before] != days[:before - 1]]) if before else np.empty(0, int)
    if len(first) < SESSIONS + 1:
        return None
    first = first[-(SESSIONS + 1):]          # the sessions needed: 14, and the close of the one before
    rows = slice(first[0], before)
    starts = first - first[0]
    last = np.r_[starts[1:], before - first[0]] - 1

    # The last, highest and lowest known value and the volume of each session.
    close = prices["close"].iloc[rows].ffill().to_numpy()[last]
    high = np.fmax.reduceat(prices["high"].to_numpy()[rows], starts)[1:]
    low = np.fmin.reduceat(prices["low"].to_numpy()[rows], starts)[1:]
    raw_volume = prices["volume"].to_numpy()[rows]
    volume = np.add.reduceat(np.nan_to_num(raw_volume), starts)[1:]
    volume[~np.logical_or.reduceat(~np.isnan(raw_volume), starts)[1:]] = np.nan

    true_range = np.maximum(high - low, np.maximum(abs(high - close[:-1]), abs(low - close[:-1])))
    is_opening = (prices.index[rows] - days[rows]) == OPENING_BAR_END
    opening = np.full_like(high, np.nan)
    which = np.searchsorted(starts, np.flatnonzero(is_opening), side="right") - 2
    opening[which[which >= 0]] = raw_volume[is_opening][which >= 0]
    tickers = prices["close"].columns
    return tuple(pd.Series(x.mean(axis=0), index=tickers) for x in (true_range, volume, opening))


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "IWM", "DIA", "MDY", "EFA", "EEM", "FXI", "EWZ", "EWJ",
        "EWW", "EWY", "EWT", "EWG", "EWH", "INDA", "KWEB", "XLB", "XLE", "XLF",
        "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE", "XBI", "IBB", "SMH",
        "XOP", "OIH", "XHB", "ITB", "XRT", "KRE", "KBE", "XME", "IYR", "VNQ",
        "GDX", "GDXJ",
    ]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "5Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = (SESSIONS + 2) * BARS_PER_SESSION

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time
        today = now.normalize()
        flatten = {ticker: 0.0 for ticker in ctx.holdings}

        # Last decision of the day (rule 8): close everything, enter nothing.
        last_decision = now.minute % BAR_MINUTES != 0
        past_early_close = _is_early_close(today) and now >= today + EARLY_CLOSE
        if last_decision or past_early_close:
            return flatten or None

        opening_end = today + OPENING_BAR_END
        if opening_end not in prices.index:
            return flatten or None

        first_open = prices["open"].loc[opening_end]
        first_high = prices["high"].loc[opening_end]
        first_low = prices["low"].loc[opening_end]
        first_close = prices["close"].loc[opening_end]
        first_volume = prices["volume"].loc[opening_end]
        direction = np.sign(first_close - first_open)

        # Trigger bars: today's completed bars starting at or after 09:35.
        in_session = (prices.index > opening_end) & (prices.index.normalize() == today)
        high = prices["high"].loc[in_session]
        low = prices["low"].loc[in_session]
        hit = (high.ge(first_high, axis=1) & (direction > 0)) | (
            low.le(first_low, axis=1) & (direction < 0)
        )
        latest = hit.index > now - pd.Timedelta(minutes=BAR_MINUTES)
        new_trigger = hit.loc[latest].any() & ~hit.loc[~latest].any()
        fresh = [t for t in self.universe if new_trigger[t] and t not in ctx.holdings]

        if not fresh and not ctx.holdings:
            return None
        stats = _prior_stats(prices, today)
        if stats is None:
            return flatten or None
        atr, average_volume, average_opening_volume = stats

        # Stops on open positions.
        target: dict[str, float | None] = {}
        gross = 0.0
        stopped_any = False
        for ticker, weight in ctx.holdings.items():
            entered = ctx.entry_date[ticker]
            since_entry = high.index > entered
            distance = STOP_ATR_FRACTION * float(atr[ticker])
            if entered.normalize() != today:
                stopped = True
            elif weight > 0:
                stop = ctx.entry_price[ticker] - distance
                stopped = bool((low.loc[since_entry, ticker] <= stop).any())
            else:
                stop = ctx.entry_price[ticker] + distance
                stopped = bool((high.loc[since_entry, ticker] >= stop).any())
            if stopped:
                target[ticker] = 0.0
                stopped_any = True
            else:
                target[ticker] = None
                gross += abs(weight)

        # Selection (rules 1-3), recomputed from today's opening bar.
        relative_volume = first_volume / average_opening_volume
        eligible = (
            (first_open > MIN_OPEN_PRICE)
            & (average_volume >= MIN_AVG_VOLUME)
            & (atr > MIN_ATR)
            & (relative_volume >= MIN_RELATIVE_VOLUME)
            & np.isfinite(relative_volume)
        )
        ranked = sorted(
            (t for t in self.universe if eligible[t]),
            key=lambda t: (-float(relative_volume[t]), t),
        )[:TOP_N]

        # Entries (rules 4-6).
        entered_any = False
        for ticker in ranked:
            if ticker not in fresh:
                continue
            entry_estimate = float(prices["close"][ticker].iloc[-1])
            size = RISK_PER_TRADE * entry_estimate / (STOP_ATR_FRACTION * float(atr[ticker]))
            size = min(size, MAX_POSITION, MAX_GROSS - gross)
            if not size > 0.0:
                continue
            target[ticker] = float(size if direction[ticker] > 0 else -size)
            gross += size
            entered_any = True

        if not stopped_any and not entered_any:
            return None
        return target
