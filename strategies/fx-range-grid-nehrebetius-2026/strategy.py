"""Helios Grid: range grid trading in EUR/GBP and AUD/USD.

Paper: Dom Inwestycyjny Nehrebetius S.A. (2026), "RiskAnalysisVector: a
trade-filtering layer for rule-based crypto and FX strategies - a 12-month
own-account study", Zenodo. doi:10.5281/zenodo.24573856

Rules (meta.json "rules"):
1. Trade EUR_GBP and AUD_USD, each with its own independent grid. Decide once per
   weekday using daily closing rates. Grid state follows from replaying the rules
   day by day over all history available, starting with no grid.
2. When a pair has no active grid, measure its range on today's close: H is the
   highest and L the lowest of the last 20 daily closes, today's included.
3. Place eight evenly spaced levels inside that range: P_k = L + k*(H-L)/9 for
   k = 1 to 8.
4. A grid may open only if each edge of the range has been bounced off at least
   twice in the 20 closes: there are at least two separate runs of consecutive
   closes at or below P_1, and at least two separate runs of consecutive closes
   at or above P_8.
5. A grid may also open only if the level spacing (H-L)/9 is at least 6 times the
   cost of one trade, taken as 2 basis points of the range midpoint (H+L)/2, that
   is (H-L)/9 >= 0.0012*(H+L)/2. If both conditions hold, the grid opens today
   and H, L and the levels stay fixed while it is active.
6. Each lower level k = 1 to 4 carries one long lot: it is bought when a daily
   close is at or below P_k and sold when a later daily close is at or above
   P_(k+1). Each upper level k = 5 to 8 carries one short lot: it is sold short
   when a close is at or above P_k and bought back when a later close is at or
   below P_(k-1). On the opening day every lot whose entry condition the close
   already meets is opened; several lots can change on one day.
7. Every lot has the same size, 12.5% of NAV. A pair's target weight is 0.125
   times (open long lots minus open short lots), so it lies between -0.5 and +0.5
   and gross exposure never exceeds 100% of NAV.
8. If a daily close is above H or below L of an active grid, the range has broken:
   close all of that pair's lots (weight 0) and end the grid. A new grid can be
   set up from the next session on, under the same conditions.
9. Send new target weights (for both pairs) only on days when at least one pair's
   open lots change; otherwise leave positions unchanged. A pair with no active
   grid has weight 0.

Implementation notes
* ``expanding = True``: every call replays both grids from the first date with 20
  closes, each day using only closes up to that day. No state is kept on self.
* On an active grid the breakout test comes first. A grid stopped today is not
  replaced until the next session. A lot cannot open and close on the same day.
* A "run" is a maximal block of consecutive closes in the edge zone within the
  20-close window; a block cut off by the window start counts as one.
* Levels are compared inclusively; a breakout is strictly outside [L, H].
* "Open lots change" compares today's lots with the previous day's replayed lots.
  Targets are also sent when a holding differs from the replayed target in sign
  (long, short or flat), which covers the backtest's first decision.
* The grid is checked on daily closes only, and orders fill at the next close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
N_LEVELS = 8
N_LONG = 4  # levels 1-4 are long lots, levels 5-8 short lots
MIN_BOUNCES = 2
MIN_SPACING = 0.0012  # 6 x 2 bp, as a fraction of the range midpoint
LOT = 0.125
FLAT = (False,) * N_LEVELS


def _count_runs(flags: list[bool]) -> int:
    """Number of separate blocks of consecutive True values."""
    runs = 0
    previous = False
    for flag in flags:
        if flag and not previous:
            runs += 1
        previous = flag
    return runs


def _new_grid(window: list[float], high: float, low: float) -> list[float] | None:
    """Levels P_1..P_8 of a grid opening on this window, or None if it may not open."""
    spacing = (high - low) / (N_LEVELS + 1)
    if spacing <= 0.0 or spacing < MIN_SPACING * (high + low) / 2.0:
        return None
    levels = [low + k * (high - low) / (N_LEVELS + 1) for k in range(1, N_LEVELS + 1)]
    if _count_runs([c <= levels[0] for c in window]) < MIN_BOUNCES:
        return None
    if _count_runs([c >= levels[-1] for c in window]) < MIN_BOUNCES:
        return None
    return levels


def _update_lots(lots: tuple[bool, ...], levels: list[float], close: float) -> tuple[bool, ...]:
    """Open lots after today's close: open lots test their exit, flat lots their entry."""
    updated = []
    for i, is_open in enumerate(lots):
        if i < N_LONG:
            updated.append(close < levels[i + 1] if is_open else close <= levels[i])
        else:
            updated.append(close > levels[i - 1] if is_open else close >= levels[i])
    return tuple(updated)


def _replay(series: pd.Series) -> tuple[tuple[bool, ...], tuple[bool, ...]]:
    """Replay one pair's grid over all closes; return (yesterday's lots, today's lots)."""
    closes = series.tolist()
    highs = series.rolling(WINDOW).max().tolist()
    lows = series.rolling(WINDOW).min().tolist()
    levels: list[float] | None = None
    high = low = 0.0
    previous = lots = FLAT
    for i in range(WINDOW - 1, len(closes)):
        previous = lots
        close = closes[i]
        if levels is not None and (close > high or close < low):
            levels = None
            lots = FLAT
            continue
        if levels is None:
            high, low = highs[i], lows[i]
            levels = _new_grid(closes[i - WINDOW + 1 : i + 1], high, low)
            if levels is None:
                continue
        lots = _update_lots(lots, levels, close)
    return previous, lots


def _sign(value: float) -> int:
    return int(value > 0.0) - int(value < 0.0)


class Strategy(BaseStrategy):
    universe = ["EUR_GBP", "AUD_USD"]
    rebalance = "D"
    lookback = WINDOW
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        targets: dict[str, float] = {}
        trade = False
        for pair in self.universe:
            previous, lots = _replay(prices[pair].dropna())
            target = float(LOT * (sum(lots[:N_LONG]) - sum(lots[N_LONG:])))
            targets[pair] = target
            if lots != previous or _sign(ctx.holdings.get(pair, 0.0)) != _sign(target):
                trade = True
        return targets if trade else None
