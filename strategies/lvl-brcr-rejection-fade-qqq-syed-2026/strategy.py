"""Lvl BRCR Rejection: sweep and reclaim of key daily levels (15-minute QQQ and SPY).

Paper: Syed, A. R. (2026), "Lvl BRCR: Breakout, Retest, Continuation and
Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator:
Definition and Multi-Timeframe Evaluation on NAS100", Zenodo.
doi:10.5281/zenodo.24500635

Rules (meta.json "rules"):
1. Run the strategy separately on QQQ and on SPY, using 15-minute regular-hours
   bars. Decide at the close of each bar from 09:45 to 15:45 US Eastern, using
   only completed bars. Each instrument has its own setups, trade and daily
   counters. Trade both long and short.
2. There are ten key levels, rebuilt each day: the high and low of each of the
   previous three sessions (six levels); the daily open (today's 09:30 open); and
   the new-week opening gap's upper edge, lower edge and midpoint, formed by the
   previous week's last close and the current week's first 09:30 open.
3. ATR is the 14-period Wilder average true range of the 15-minute bars,
   computed continuously across sessions and taken at the current bar.
4. Arm a long sweep at a level L when the previous bar closed above L and the
   current bar's low goes below L. Arm a short sweep when the previous bar closed
   below L and the current high goes above L. Setups are tracked separately for
   every level and direction and are cleared at the start of each day. For the
   first bar of a day the previous close is the last bar of the prior session.
5. A long signal occurs when, on the sweep bar itself or one of the next 10 bars,
   a bar closes above L and also closes above its own open. A short signal is the
   mirror case. If 10 bars after the sweep bar pass without a signal, drop the
   setup.
6. Drop a long setup, with no signal, if any low since arming is more than
   2.5 ATR below L; drop a short setup if any high is more than 2.5 ATR above L.
   A dropped or used setup needs a fresh sweep before it can signal.
7. Entry E is the signal bar's close. The long stop S is the lowest low from the
   sweep bar through the signal bar, minus 0.3 ATR. The short stop is the highest
   high over those bars, plus 0.3 ATR. The risk is rho = |E - S|.
8. Take a signal only if that instrument has no open trade, has made fewer than
   3 trades today and has not already traded from that level today. If several
   signals occur on one bar, take the first in this level order: previous day
   high, low, two days back high, low, three days back high, low, daily open, gap
   upper edge, gap lower edge, gap midpoint; discard the others. Signals that
   arrive while a trade is open are lost.
9. Skip the trade if rho is greater than 2.5 ATR.
10. Targets: among the other nine key levels in the trade direction, consider
    those between 1R and 8R from E (R = rho). Going outward from the nearest,
    keep up to three that are each at least 0.25R from the previously kept one.
11. If no level qualifies, the targets are E plus 1R, 2R and 3R in the trade
    direction. If the furthest level target is closer than 2R, add a 2R target;
    if there are already three targets, or the furthest one is within 0.25R of
    2R, replace the furthest with the 2R target instead.
12. Split the position equally among the targets. From the first bar after entry,
    at each bar close check the stop first: if the bar's low (long) or high
    (short) reached the stop, close what remains. Otherwise close one portion for
    every target the bar's high (long) or low (short) reached. After the first
    target is hit, move the stop to E; the new stop applies from the following
    bar.
13. All positions are closed at the end of the day: at one minute before the
    close, set both instruments to zero so the order fills at the close.
14. Size each trade to risk 1% of NAV: the absolute weight is 0.01 x E / rho,
    capped at 1.0 per instrument, positive for long and negative for short. After
    a partial exit the weight is the original weight times the share of portions
    still open. Cash is idle when there is no trade.

Implementation notes
* No state is kept between calls. Each decision replays today's completed bars
  from the first one, which rebuilds the setups, the open trade, the daily trade
  count and the used levels. Stops and targets are checked on bar highs and lows,
  and the orders fill a minute after the bar closes.
* An order is sent only when the latest bar opens, trims or closes a trade;
  otherwise the position is kept (None).
* A setup that is already armed is not re-armed by a further sweep: it keeps its
  original sweep bar, bar count and extreme. A signal consumes the setup whether
  or not the trade is taken.
* The 2.5 ATR drop compares the extreme since the sweep with the current ATR.
* Levels already traded today are removed before picking the first signal on a
  bar. A trade skipped for a wide stop does not count toward the daily limit or
  use up its level.
* A trade closed on a bar frees the slot for a signal on that same bar.
* ATR is an exponential average with alpha 1/14 over the window (about 20
  sessions), so the choice of seed has no material effect.
* On the regular early-close days (3 July, the day after Thanksgiving, Christmas
  Eve) a 13:00 decision, if the engine makes one, also leaves the book flat.
* Gross exposure is limited to 2: if a kept position has drifted above 1.0, a new
  order in the other instrument is trimmed to fit.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FIELDS = ["open", "high", "low", "close"]
PRIOR_SESSIONS = 3
ATR_PERIOD = 14
BARS_AFTER_SWEEP = 10
DROP_ATR = 2.5
STOP_BUFFER_ATR = 0.3
MAX_RISK_ATR = 2.5
MAX_TRADES_PER_DAY = 3
MIN_TARGET_R = 1.0
MAX_TARGET_R = 8.0
TARGET_SPACING_R = 0.25
MAX_LEVEL_TARGETS = 3
FALLBACK_TARGETS_R = [1.0, 2.0, 3.0]
REQUIRED_TARGET_R = 2.0
RISK_PER_TRADE = 0.01
MAX_WEIGHT = 1.0
MAX_GROSS = 2.0


@dataclass
class Trade:
    direction: int          # +1 long, -1 short
    entry: float
    stop: float
    targets: list[float]    # targets not yet reached, one portion each
    portions: int
    weight: float           # signed weight at entry

    def open_weight(self) -> float:
        return self.weight * len(self.targets) / self.portions


def _early_close(date: pd.Timestamp) -> bool:
    if date.month == 11:
        return date.day_of_week == 4 and 23 <= date.day <= 29
    return date.day_of_week <= 3 and (date.month, date.day) in ((7, 3), (12, 24))


def _key_levels(bars: pd.DataFrame, days: pd.DatetimeIndex) -> list[float] | None:
    """Today's ten levels in priority order, or None if history is too short."""
    daily = bars.groupby(days).agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    prior = daily.iloc[:-1]
    # One extra session, because the oldest one in the window may be incomplete.
    if len(prior) <= PRIOR_SESSIONS:
        return None
    week_start = daily.index - pd.to_timedelta(daily.index.day_of_week, unit="D")
    this_week = week_start == week_start[-1]
    earlier_closes = daily["close"][~this_week]
    if earlier_closes.empty:
        return None
    last_close = float(earlier_closes.iloc[-1])
    week_open = float(daily["open"][this_week].iloc[0])

    levels: list[float] = []
    for back in range(1, PRIOR_SESSIONS + 1):
        levels.append(float(prior["high"].iloc[-back]))
        levels.append(float(prior["low"].iloc[-back]))
    levels.append(float(daily["open"].iloc[-1]))
    levels.append(max(last_close, week_open))
    levels.append(min(last_close, week_open))
    levels.append((last_close + week_open) / 2.0)
    return levels


def _targets(entry: float, risk: float, direction: int, other_levels: list[float]) -> list[float]:
    kept: list[float] = []  # distances from the entry in units of R
    for r in sorted(direction * (level - entry) / risk for level in other_levels):
        if not MIN_TARGET_R <= r <= MAX_TARGET_R:
            continue
        if kept and r - kept[-1] < TARGET_SPACING_R:
            continue
        kept.append(r)
        if len(kept) == MAX_LEVEL_TARGETS:
            break

    if not kept:
        kept = list(FALLBACK_TARGETS_R)
    elif kept[-1] < REQUIRED_TARGET_R:
        if len(kept) == MAX_LEVEL_TARGETS or REQUIRED_TARGET_R - kept[-1] < TARGET_SPACING_R:
            kept[-1] = REQUIRED_TARGET_R
        else:
            kept.append(REQUIRED_TARGET_R)
    return [entry + direction * r * risk for r in kept]


def _replay(bars: pd.DataFrame) -> tuple[float, bool]:
    """Replay today's bars: (target weight now, whether the latest bar changed it)."""
    days = bars.index.normalize()
    levels = _key_levels(bars, days)
    if levels is None:
        return 0.0, False

    opens, highs, lows, closes = (bars[name].to_numpy(dtype=float) for name in FIELDS)
    previous = bars["close"].shift(1).to_numpy(dtype=float)
    true_range = np.fmax(highs - lows, np.fmax(np.abs(highs - previous), np.abs(lows - previous)))
    atr = pd.Series(true_range).ewm(alpha=1.0 / ATR_PERIOD, adjust=False).mean().to_numpy()

    setups: dict[tuple[int, int], tuple[int, float]] = {}  # (level, direction): (bars since sweep, extreme)
    used_levels: set[int] = set()
    trades_today = 0
    trade: Trade | None = None
    changed = False

    for i in range(len(bars) - int((days == days[-1]).sum()), len(bars)):
        o, h, low, c, a = opens[i], highs[i], lows[i], closes[i], atr[i]
        changed = False

        # 1. Manage the open trade: stop first, then targets.
        if trade is not None:
            d = trade.direction
            adverse, favourable = (low, h) if d == 1 else (h, low)
            if d * (adverse - trade.stop) <= 0:
                trade = None
                changed = True
            else:
                remaining = [t for t in trade.targets if d * (favourable - t) < 0]
                if len(remaining) < len(trade.targets):
                    trade.targets = remaining
                    trade.stop = trade.entry  # tested from the next bar
                    changed = True
                    if not remaining:
                        trade = None

        # 2. Update armed setups, arm new ones and collect signals in level order.
        signals: list[tuple[int, int, float]] = []
        for k, level in enumerate(levels):
            for d in (1, -1):
                far = low if d == 1 else h
                key = (k, d)
                if key in setups:
                    age, extreme = setups.pop(key)
                    age += 1
                    extreme = min(extreme, far) if d == 1 else max(extreme, far)
                elif d * (closes[i - 1] - level) > 0 and d * (far - level) < 0:
                    age, extreme = 0, far
                else:
                    continue
                if d * (level - extreme) > DROP_ATR * a:
                    continue
                if d * (c - level) > 0 and d * (c - o) > 0:
                    signals.append((k, d, extreme))
                elif age < BARS_AFTER_SWEEP:
                    setups[key] = (age, extreme)

        # 3. At most one new entry.
        if trade is None and trades_today < MAX_TRADES_PER_DAY:
            for k, d, extreme in signals:
                if k in used_levels:
                    continue
                entry = float(c)
                stop = float(extreme - d * STOP_BUFFER_ATR * a)
                risk = abs(entry - stop)
                if risk <= MAX_RISK_ATR * a:
                    others = [level for j, level in enumerate(levels) if j != k]
                    targets = _targets(entry, risk, d, others)
                    weight = d * min(RISK_PER_TRADE * entry / risk, MAX_WEIGHT)
                    trade = Trade(d, entry, stop, targets, len(targets), weight)
                    trades_today += 1
                    used_levels.add(k)
                    changed = True
                break  # the other signals on this bar are discarded

    target = 0.0 if trade is None else float(trade.open_weight())
    return target, changed


class Strategy(BaseStrategy):
    universe = ["QQQ", "SPY"]
    rebalance = "I"
    decision_times = [
        "09:45", "10:00", "10:15", "10:30", "10:45", "11:00", "11:15", "11:30",
        "11:45", "12:00", "12:15", "12:30", "12:45", "13:00", "13:15", "13:30",
        "13:45", "14:00", "14:15", "14:30", "14:45", "15:00", "15:15", "15:30",
        "15:45", "close-1",
    ]
    bar = "15Min"
    fields = ["open", "high", "low", "close"]
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        # "close-1" is the only decision at minute 59.
        if ctx.time.minute == 59 or (_early_close(ctx.date) and ctx.time.hour >= 13):
            return {ticker: 0.0 for ticker in self.universe}

        orders: dict[str, float | None] = {}
        for ticker in self.universe:
            orders[ticker] = None
            bars = pd.DataFrame({name: prices[name][ticker] for name in FIELDS}).dropna()
            if bars.empty or bars.index[-1] != prices.index[-1]:
                continue  # no new bar for this instrument
            target, changed = _replay(bars)
            if changed or (target == 0.0 and ticker in ctx.holdings):
                orders[ticker] = target

        if all(weight is None for weight in orders.values()):
            return None

        kept = sum(abs(ctx.holdings.get(t, 0.0)) for t, w in orders.items() if w is None)
        new = sum(abs(w) for w in orders.values() if w is not None)
        if new > 0.0 and kept + new > MAX_GROSS:
            scale = max(MAX_GROSS - kept, 0.0) / new
            orders = {t: (None if w is None else float(w * scale)) for t, w in orders.items()}
        return orders
