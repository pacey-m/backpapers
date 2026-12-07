"""Commodity ETF session reversal (overnight vs daytime).

Paper: Wu, Z. and Pinsky, E. (2026), "Overnight and Daytime Returns in Commodity
ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing?",
Commodities 5(4), 26. doi:10.3390/commodities5040026

Rules (meta.json "rules"):
1. Universe: DBA, DBB, DBC, DBE, DBO, GLD, SLV, USO, UNG. Each ETF has its own
   slice of 1/9 of NAV and is treated independently.
2. Data: 1-minute regular-hours bars (09:30-16:00 US Eastern).
3. Morning decision at 09:30 (fills at 09:31). For each ETF, compute the
   overnight return as the open of today's first 1-minute bar (09:30) divided by
   the previous session's last close (16:00), minus 1.
4. If that overnight return is negative, the target weight for the daytime
   session is +1/9. If it is positive, the target weight is -1/9. If it is
   exactly zero or a price is missing, the target weight is 0.
5. Afternoon decision at close-1 (15:59, fills at the 16:00 close). For each
   ETF, compute the daytime return as the latest available price at the decision
   (close of the most recent 1-minute bar) divided by today's 09:30 open, minus 1.
6. If that daytime return is negative, the target weight for the overnight
   session (held from today's close to the next open) is +1/9. If it is
   positive, the target weight is -1/9. If it is zero or a price is missing,
   the target weight is 0.
7. So each ETF always carries either a long, a short or no position, and the
   position is re-decided twice per day. Gross exposure is at most 1 (nine
   slices of 1/9), with no leverage. Capital not in positions stays as cash
   earning nothing.
8. Trades only occur when a slice's target weight changes. Costs are the engine
   default of 5 bps per unit traded.

Implementation notes
* The engine only passes bars completed by the decision time, and bars are
  indexed by their END time. At 09:30 no bar of today exists yet, so the open of
  the 09:30-09:31 bar cannot be seen then. The morning decision therefore runs
  at "09:31", the first moment that bar (index 09:31) is complete; it fills at
  the price of the minute ending 09:32, one minute later than the rules say.
* Today's open = the "open" field of today's first bar in the window; if that
  value is missing for an ETF, its weight is 0. The previous close = the last
  available 1-minute close of the previous session (16:00, or the early close).
  The latest price at close-1 = the last available 1-minute close today.
* If the window contains no bar of today or no previous session, the target is 0.
* Rule 8: when an ETF's target equals the position it already holds (same
  sign), the strategy returns None for it, so the slice is kept as is (drifting
  with its price) and not re-traded; only changes of target are traded.
* lookback = 600 one-minute bars always covers today's bars up to 15:59 plus
  the whole previous session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["DBA", "DBB", "DBC", "DBE", "DBO", "GLD", "SLV", "USO", "UNG"]
SLICE = 1.0 / 9.0
MIDDAY_MINUTES = 12 * 60


def _fade(ret: float) -> float:
    """Target weight opposite to the sign of the previous session's return."""
    if ret is None or not math.isfinite(ret):
        return 0.0
    if ret < 0.0:
        return SLICE
    if ret > 0.0:
        return -SLICE
    return 0.0


def _ratio_return(num: float, den: float) -> float:
    if not (math.isfinite(num) and math.isfinite(den)) or num <= 0.0 or den <= 0.0:
        return float("nan")
    return num / den - 1.0


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "I"
    decision_times = ["09:31", "close-1"]
    bar = "1Min"
    fields = ["open", "close"]
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        zeros = {t: 0.0 for t in self.universe}
        if len(prices) == 0:
            return self._apply(zeros, ctx)

        opens = prices["open"].reindex(columns=self.universe)
        closes = prices["close"].reindex(columns=self.universe)
        days = prices.index.normalize()
        last_day = days[-1]

        now = ctx.time if ctx.time is not None else prices.index[-1]
        if last_day.date() != now.date():
            return self._apply(zeros, ctx)  # no completed bar of today yet

        today_mask = days == last_day
        first_open = opens[today_mask].iloc[0]

        morning = now.hour * 60 + now.minute < MIDDAY_MINUTES
        targets: dict[str, float] = {}
        if morning:
            prev_mask = days < last_day
            if not prev_mask.any():
                return self._apply(zeros, ctx)
            prev_day = days[prev_mask][-1]
            prev_close = closes[days == prev_day].ffill().iloc[-1]
            for t in self.universe:
                targets[t] = _fade(_ratio_return(float(first_open[t]), float(prev_close[t])))
        else:
            latest = closes[today_mask].ffill().iloc[-1]
            for t in self.universe:
                targets[t] = _fade(_ratio_return(float(latest[t]), float(first_open[t])))
        return self._apply(targets, ctx)

    def _apply(self, targets: dict[str, float], ctx: Context) -> dict[str, float | None]:
        """Keep slices whose target side equals the current position (rule 8)."""
        out: dict[str, float | None] = {}
        for t in self.universe:
            target = float(targets.get(t, 0.0))
            held = float(ctx.holdings.get(t, 0.0))
            if target == 0.0:
                out[t] = None if held == 0.0 else 0.0
            elif held != 0.0 and (held > 0.0) == (target > 0.0):
                out[t] = None
            else:
                out[t] = target
        return out
