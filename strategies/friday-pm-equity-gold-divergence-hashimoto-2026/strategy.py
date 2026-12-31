"""Friday afternoon trailing-stop divergence: tighter exits for equities, full trail for gold.

Paper: Hashimoto, K. (2026), "SMT Formal Verification of Quantitative Execution
Invariants and the Friday Afternoon Cross-Asset Exit Divergence: Microsoft Z3
Theorem Proving, Opening Range Compression Gates, and Pre-Weekend Equity vs.
Safe-Haven Gold Asymmetry", SSRN 7684999. doi:10.2139/ssrn.7684999

Rules (meta.json "rules"):
1. Traded: the equity sleeve SMH, QQQ, XLK, ARKK; the gold sleeve GLD. Long
   only. NVDA, AMD, AVGO, MU, AMAT, AAPL, MSFT, AMZN, GOOGL, META, NFLX and TSLA
   are signals only and always have weight 0. 30-minute regular-hours bars;
   decide at 10:00, 10:30, 11:00 and every 30 minutes up to 15:30 ET.
2. Morning compression gate: for each signal stock, opening range width =
   (high - low of the 09:30-10:00 bar) / the 09:30 open. The day is "compressed"
   for equities if the median of the widths is below 0.75%.
3. Entry, 10:30 to 15:30, for a flat ETF: buy when the latest completed bar
   closes above that ETF's opening-range high. On a compressed day an equity ETF
   also needs opening relative volume >= 1.5 (09:30-10:00 volume / its average
   over the previous 20 sessions). GLD has no compression or volume condition.
   At most one entry per ETF per day, and no re-entry on the day of an exit.
4. Initial size: risk 0.5% of NAV over an initial stop distance d0 of one ATR14
   (completed daily sessions before the entry day). Weight = 0.005 /
   (d0 / entry price), capped at 0.30.
5. Scale-in: the first time a completed bar closes at or above entry + 0.80 x d0,
   add 30% of the initial weight (once). From then on the stop may never be
   below the original entry price.
6. Trailing stop: M is the highest bar high since entry, starting from the entry
   price. Trailing level = M - gamma x ATR14 (sessions before the current day),
   gamma = 1.00. Before the scale-in the stop is max(trailing level, entry - d0);
   after it, max(trailing level, entry).
7. Friday equity tightening: on Fridays, from 11:00 ET onward, gamma = 0.75 for
   any equity ETF position whose latest close is above its entry price.
8. Gold keeps gamma = 1.00 at all times.
9. Exit: if the latest completed bar closes at or below the current stop, sell
   the whole position. Otherwise hold it, overnight and over weekends; no profit
   target, time exit or end-of-day exit.

Implementation notes
* Stops are close-based: they are checked only on 30-minute bar closes at the
  decision times.
* Daily high, low and close are built from the 30-minute bars. ATR14 is the
  simple mean of the 14 true ranges before the day.
* If fewer than 8 signal stocks have an opening bar, the day is compressed.
* The exit is checked before the scale-in.
* The strategy keeps no state:
  - The scale-in counts as done when the held weight is at least 1.15 x the
    initial weight (between the initial 1.0 x and the scaled 1.3 x).
  - Only the first qualifying breakout bar of a day can open a position, which
    gives one entry per day.
  - To block re-entry after a position carried from an earlier day is stopped
    out, the rules are replayed over the earlier bars of the window (with the
    bar close as the fill price).
* For a position older than the window, M and the scale-in test use the bars in
  the window, and d0 is the earliest ATR14 available there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = ["SMH", "QQQ", "XLK", "ARKK"]
TRADED = EQUITY + ["GLD"]
SIGNAL = ["NVDA", "AMD", "AVGO", "MU", "AMAT", "AAPL", "MSFT", "AMZN", "GOOGL",
          "META", "NFLX", "TSLA"]

OPEN_BAR = 10 * 60            # end time of the 09:30-10:00 bar, minutes after midnight
FIRST_ENTRY = 10 * 60 + 30
LAST_DECISION = 15 * 60 + 30
TIGHTEN_FROM = 11 * 60

COMPRESSION_WIDTH = 0.0075
MIN_SIGNAL_NAMES = 8
MIN_REL_VOLUME = 1.5
VOLUME_SESSIONS = 20
ATR_SESSIONS = 14

RISK = 0.005
WEIGHT_CAP = 0.30
SCALE_TRIGGER = 0.80          # in units of d0
SCALE_ADD = 0.30              # fraction of the initial weight
SCALED_CUTOFF = 1.15          # held / initial weight above this = already scaled in
GAMMA = 1.00
GAMMA_FRIDAY = 0.75
FRIDAY = 4


def _stop(ticker: str, friday: bool, minute: int, close: float, entry: float,
          peak: float, d0: float, atr: float, scaled: bool) -> float:
    """Current stop level of one position."""
    tighten = ticker in EQUITY and friday and minute >= TIGHTEN_FROM and close > entry
    gamma = GAMMA_FRIDAY if tighten else GAMMA
    floor = entry if scaled else entry - d0
    return max(peak - gamma * atr, floor)


def _exited_earlier_today(ticker: str, day: np.ndarray, minute: np.ndarray,
                          friday: np.ndarray, close: np.ndarray, high: np.ndarray,
                          atr: np.ndarray, breakout: np.ndarray) -> bool:
    """Replay the rules for one ETF over the bars before the latest one."""
    today = day[-1]
    held = scaled = False
    entry = peak = d0 = 0.0
    traded_day = -1
    for i in range(len(day) - 1):
        d = day[i]
        c = float(close[i])
        if held:
            peak = max(peak, float(high[i]))
            scaled = scaled or c >= entry + SCALE_TRIGGER * d0
            if minute[i] <= LAST_DECISION:
                stop = _stop(ticker, bool(friday[d]), int(minute[i]), c, entry,
                             peak, d0, float(atr[d]), scaled)
                if c <= stop:
                    if d == today:
                        return True
                    held = False
                    traded_day = d
        elif breakout[i] and d != traded_day and atr[d] > 0.0:
            held = True
            scaled = False
            entry = peak = c
            d0 = float(atr[d])
            traded_day = d
    return False


class Strategy(BaseStrategy):
    universe = ["SMH", "QQQ", "XLK", "ARKK", "GLD", "NVDA", "AMD", "AVGO", "MU",
                "AMAT", "AAPL", "MSFT", "AMZN", "GOOGL", "META", "NFLX", "TSLA"]
    rebalance = "I"
    decision_times = ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30",
                      "13:00", "13:30", "14:00", "14:30", "15:00", "15:30"]
    bar = "30Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time.hour * 60 + ctx.time.minute
        entry_window = FIRST_ENTRY <= now <= LAST_DECISION
        holding = any(ctx.holdings.get(t, 0.0) > 0.0 for t in TRADED)
        if not holding and not entry_window:
            return None

        index = prices.index
        minute = (index.hour * 60 + index.minute).to_numpy()
        day, days = pd.factorize(index.normalize())
        n_days = len(days)
        friday = np.asarray(days.day_of_week) == FRIDAY
        opening = minute == OPEN_BAR
        open_days = day[opening]

        close = prices["close"][TRADED].to_numpy(dtype=float)
        high = prices["high"][TRADED].to_numpy(dtype=float)
        volume = prices["volume"][TRADED].to_numpy(dtype=float)

        # ATR14 for each day, from the sessions before it.
        day_high = prices["high"][TRADED].groupby(day).max().to_numpy(dtype=float)
        day_low = prices["low"][TRADED].groupby(day).min().to_numpy(dtype=float)
        day_close = prices["close"][TRADED].groupby(day).last().to_numpy(dtype=float)
        prev_close = np.vstack([np.full((1, len(TRADED)), np.nan), day_close[:-1]])
        true_range = np.maximum(
            day_high - day_low,
            np.maximum(np.abs(day_high - prev_close), np.abs(day_low - prev_close)),
        )
        atr = pd.DataFrame(true_range).rolling(ATR_SESSIONS).mean().shift(1).to_numpy()

        # Opening-range high and relative opening volume per day.
        or_high = np.full((n_days, len(TRADED)), np.nan)
        or_high[open_days] = high[opening]
        or_volume = np.full((n_days, len(TRADED)), np.nan)
        or_volume[open_days] = volume[opening]
        average = np.full((n_days, len(TRADED)), np.nan)
        for j in range(len(TRADED)):
            series = pd.Series(or_volume[:, j]).dropna()
            average[series.index.to_numpy(), j] = (
                series.rolling(VOLUME_SESSIONS).mean().shift(1).to_numpy()
            )
        rel_volume = or_volume / np.where(average > 0.0, average, np.nan)

        # Compression gate (compressed unless enough names show a wide median range).
        signal_open = prices["open"][SIGNAL].to_numpy(dtype=float)[opening]
        signal_high = prices["high"][SIGNAL].to_numpy(dtype=float)[opening]
        signal_low = prices["low"][SIGNAL].to_numpy(dtype=float)[opening]
        widths = pd.DataFrame((signal_high - signal_low) / signal_open)
        wide = ((widths.count(axis=1) >= MIN_SIGNAL_NAMES)
                & (widths.median(axis=1) >= COMPRESSION_WIDTH)).to_numpy()
        compressed = np.ones(n_days, dtype=bool)
        compressed[open_days] = ~wide

        volume_ok = ~compressed[:, None] | (rel_volume >= MIN_REL_VOLUME)
        volume_ok[:, TRADED.index("GLD")] = True
        in_window = (minute >= FIRST_ENTRY) & (minute <= LAST_DECISION)
        breakout = (close > or_high[day]) & volume_ok[day] & in_window[:, None]

        today = day[-1]
        earlier_today = day[:-1] == today
        target: dict[str, float | None] = {t: None for t in TRADED}

        for j, ticker in enumerate(TRADED):
            last = float(close[-1, j])
            atr_now = float(atr[today, j])
            if not np.isfinite(last) or not atr_now > 0.0:
                continue
            held = ctx.holdings.get(ticker, 0.0)

            if held > 0.0:
                entry = float(ctx.entry_price[ticker])
                entered = ctx.entry_date[ticker]
                known = np.flatnonzero(np.isfinite(atr[:, j]))
                entry_day = days.searchsorted(entered.normalize())
                pos = min(int(np.searchsorted(known, entry_day)), len(known) - 1)
                d0 = float(atr[known[pos], j])

                since = np.asarray(index > entered)
                peak = float(np.fmax.reduce(high[since, j], initial=entry))
                initial = min(WEIGHT_CAP, RISK * entry / d0)
                added = held >= SCALED_CUTOFF * initial
                triggered = added or bool(
                    (close[since, j] >= entry + SCALE_TRIGGER * d0).any()
                )

                stop = _stop(ticker, bool(friday[today]), now, last, entry,
                             peak, d0, atr_now, triggered)
                if last <= stop:
                    target[ticker] = 0.0
                elif triggered and not added:
                    target[ticker] = float(initial * (1.0 + SCALE_ADD))

            elif entry_window and breakout[-1, j]:
                if breakout[:-1, j][earlier_today].any():
                    continue
                if _exited_earlier_today(ticker, day, minute, friday, close[:, j],
                                         high[:, j], atr[:, j], breakout[:, j]):
                    continue
                target[ticker] = float(min(WEIGHT_CAP, RISK * last / atr_now))

        if all(w is None for w in target.values()):
            return None
        return target
