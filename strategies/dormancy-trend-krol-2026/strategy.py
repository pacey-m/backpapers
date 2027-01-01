"""Momentum plus dormancy-filtered Turtle breakouts on SPY, GLD and USO.

Paper: Krol, O. (2026), "Steretic Logic as a Risk Filter for Trend-Following
Trading Systems: Gains over Classical Rules and Limits of the Theory", Zenodo.
doi:10.5281/zenodo.24969583

Rules (meta.json "rules"):
1. Universe: SPY, GLD and USO, each handled separately with daily
   regular-session bars (open, high, low, close). The function decides once a
   day at the close, and orders fill one minute later, which is the next
   session's open.
2. True range of a day is the largest of high minus low, |high minus previous
   close| and |low minus previous close|. ATR20 and ATR100 are simple averages
   of true range over the last 20 and 100 daily bars. N is ATR20.
3. Momentum sleeve: at the last session of each month, compare each ETF's close
   with its close 12 month-ends earlier. Go long if it is higher and short
   otherwise. The direction and size stay fixed until the next month-end.
4. Momentum size: the absolute weight is 0.01 x close / (2 x N), measured at
   that month-end.
5. Breakout sleeve entry: when flat in an ETF's breakout sleeve, signal long if
   today's high is above the highest high of the previous 55 sessions, and short
   if today's low is below the lowest low of the previous 55 sessions. If both
   happen on one day, take no entry. Enter at the next open, with no adding to
   an open position.
6. Dormancy filter: take a breakout only if ATR20 / ATR100 is at most 0.8, both
   measured through the session before the breakout day. Otherwise skip that
   signal. A later new 55-day extreme is tested again.
7. Breakout exits: the stop is 2N from the entry price (below for longs, above
   for shorts), with N fixed at its value from the session before the breakout
   day. A long also exits when today's low is below the lowest low of the
   previous 20 sessions, and a short when today's high is above the highest high
   of the previous 20 sessions. A long is stopped when today's low reaches the
   stop, a short when today's high reaches it. Any exit triggered during the day
   is executed at the next open.
8. Breakout size: the absolute weight is 0.01 x entry reference close / (2 x N),
   with the close taken on the breakout day. The weight stays fixed for the life
   of the trade.
9. Portfolio: each ETF's target weight is the momentum weight plus the breakout
   weight (they may offset). If the sum of absolute weights over the three ETFs
   exceeds 2, scale all weights down proportionally to 2. Unused capital stays
   in cash.

Implementation notes
* The breakout sleeve is rebuilt on every call by replaying the daily bars in
  the window, starting flat once ATR100 is available for the previous session.
  A trade already open in the replay at the engine's first decision is taken on
  then.
* The entry price is the open of the session after the signal. Stop and 20-day
  exit checks start on that session. After an exit, a new breakout can be
  signalled from the following session.
* The N used for breakout size is the same fixed N as for the stop (ATR20 of the
  session before the breakout day).
* Momentum uses the most recent completed month-end and needs 12 earlier ones.
* A ticker is traded only when its target differs from the previous session's
  target, or when the sign of the holding does not match the target. Otherwise
  the position is kept and drifts. The gross cap is applied to targets, so it
  takes effect only when targets change. If kept (drifted) positions plus new
  targets would exceed the cap, all three are reset to their targets.
* lookback = 500 daily bars.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ATR_FAST = 20
ATR_SLOW = 100
ENTRY_DAYS = 55
EXIT_DAYS = 20
MAX_ATR_RATIO = 0.8
STOP_N = 2.0
RISK = 0.01
MOMENTUM_MONTHS = 12
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-9
FIELDS = ["open", "high", "low", "close"]


def _momentum(day: int, month_ends: np.ndarray, close: np.ndarray, atr: np.ndarray) -> float:
    """Momentum sleeve target weight after the close of bar ``day``."""
    done = month_ends[month_ends <= day]
    if len(done) <= MOMENTUM_MONTHS:
        return 0.0
    latest = done[-1]
    earlier = done[-1 - MOMENTUM_MONTHS]
    n = float(atr[latest])
    if not n > 0.0:
        return 0.0
    direction = 1.0 if close[latest] > close[earlier] else -1.0
    return direction * RISK * float(close[latest]) / (STOP_N * n)


def _breakout(
    open_: np.ndarray,
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr_fast: np.ndarray,
    atr_slow: np.ndarray,
) -> tuple[float, float]:
    """Breakout sleeve targets after the previous close and after the latest close."""
    side = 0
    size = 0.0
    entry_bar = 0
    entry_n = 0.0
    stop = 0.0
    previous = 0.0
    current = 0.0
    for i in range(ATR_SLOW + 1, len(close)):
        previous = current
        if side != 0:
            if i == entry_bar:
                stop = open_[i] - side * STOP_N * entry_n
            if side > 0:
                hit = low[i] <= stop or low[i] < low[i - EXIT_DAYS:i].min()
            else:
                hit = high[i] >= stop or high[i] > high[i - EXIT_DAYS:i].max()
            if hit:
                side = 0
        else:
            up = high[i] > high[i - ENTRY_DAYS:i].max()
            down = low[i] < low[i - ENTRY_DAYS:i].min()
            if up != down:
                n = float(atr_fast[i - 1])
                slow = float(atr_slow[i - 1])
                if n > 0.0 and slow > 0.0 and n / slow <= MAX_ATR_RATIO:
                    side = 1 if up else -1
                    entry_bar = i + 1
                    entry_n = n
                    size = RISK * float(close[i]) / (STOP_N * n)
        current = side * size
    return previous, current


def _capped(raw: dict[str, float]) -> dict[str, float]:
    """Scale all weights down proportionally if gross exposure exceeds the cap."""
    gross = sum(abs(w) for w in raw.values())
    if gross <= MAX_GROSS:
        return dict(raw)
    scale = MAX_GROSS / gross * (1.0 - ROUNDING_MARGIN)
    return {t: w * scale for t, w in raw.items()}


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD", "USO"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["open", "high", "low", "close"]
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        raw_before: dict[str, float] = {}
        raw_now: dict[str, float] = {}
        for ticker in self.universe:
            raw_before[ticker], raw_now[ticker] = self._raw_targets(prices, ticker, ctx)

        before = _capped(raw_before)
        target = _capped(raw_now)

        changed = {
            t: target[t] != before[t]
            or np.sign(target[t]) != np.sign(ctx.holdings.get(t, 0.0))
            for t in self.universe
        }
        if not any(changed.values()):
            return None

        gross_after = sum(
            abs(target[t]) if changed[t] else abs(ctx.holdings.get(t, 0.0))
            for t in self.universe
        )
        if gross_after > MAX_GROSS:
            return {t: float(target[t]) for t in self.universe}
        return {t: (float(target[t]) if changed[t] else None) for t in self.universe}

    def _raw_targets(self, prices: pd.DataFrame, ticker: str, ctx: Context) -> tuple[float, float]:
        """Uncapped (momentum + breakout) targets at the previous and latest close."""
        bars = pd.DataFrame({f: prices[f][ticker] for f in FIELDS}).dropna()
        count = len(bars)
        if count <= ATR_SLOW + 1:
            return 0.0, 0.0

        prev_close = bars["close"].shift(1)
        true_range = pd.concat(
            [
                bars["high"] - bars["low"],
                (bars["high"] - prev_close).abs(),
                (bars["low"] - prev_close).abs(),
            ],
            axis=1,
        ).max(axis=1, skipna=False)
        atr_fast = true_range.rolling(ATR_FAST).mean().to_numpy()
        atr_slow = true_range.rolling(ATR_SLOW).mean().to_numpy()

        month = np.asarray(bars.index.year) * 12 + np.asarray(bars.index.month)
        is_end = np.append(month[1:] != month[:-1], ctx.is_month_end)
        month_ends = np.flatnonzero(is_end)

        close = bars["close"].to_numpy()
        breakout_before, breakout_now = _breakout(
            bars["open"].to_numpy(),
            bars["high"].to_numpy(),
            bars["low"].to_numpy(),
            close,
            atr_fast,
            atr_slow,
        )
        before = _momentum(count - 2, month_ends, close, atr_fast) + breakout_before
        now = _momentum(count - 1, month_ends, close, atr_fast) + breakout_now
        return float(before), float(now)
