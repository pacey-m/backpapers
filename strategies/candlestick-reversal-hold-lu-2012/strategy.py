"""Two-day candlestick reversal patterns, held until the opposite pattern.

Paper: Lu, T.-H., Shiu, Y.-M. and Liu, T.-C. (2012), "Profitable candlestick
trading strategies - The evidence from a new perspective", Review of Financial
Economics. doi:10.1016/j.rfe.2012.02.001

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM and the nine Select Sector SPDRs (XLB, XLE, XLF,
   XLI, XLK, XLP, XLU, XLV, XLY), 12 ETFs in total. Use 1-day bars (open,
   high, low, close of the regular session) and decide once per day at the
   close; orders fill at the next session's open.
2. Notation: day 2 is the session just ended, day 1 the session before it.
   Body = |close - open|. 'Long body' means body/open >= 0.5%.
3. Bullish patterns (any one triggers a bullish signal), all requiring a
   downtrend, meaning day 1 close < close 4 sessions before day 1:
   (a) bullish engulfing: day 1 black (close<open) with a long body, day 2
   white (close>open), day 2 open <= day 1 close and day 2 close >= day 1 open;
   (b) piercing line: day 1 black with a long body, day 2 white, day 2 open <
   day 1 low, day 2 close above the midpoint of day 1's body and below day 1
   open; (c) bullish harami: day 1 black with a long body, day 2 white, and
   day 2 open and close both inside day 1's body (open > day 1 close,
   close < day 1 open).
4. Bearish patterns (mirror image), requiring an uptrend, meaning day 1 close
   > close 4 sessions before day 1: (a) bearish engulfing: day 1 white with a
   long body, day 2 black, day 2 open >= day 1 close and day 2 close <= day 1
   open; (b) dark cloud cover: day 1 white with a long body, day 2 black, day
   2 open > day 1 high, day 2 close below the midpoint of day 1's body and
   above day 1 open; (c) bearish harami: day 1 white with a long body, day 2
   black, and day 2 open and close both inside day 1's body.
5. State per ETF: on a bullish signal, set the position to long. On a bearish
   signal, set it to short. If neither occurs, keep the existing position (no
   change). If both occur on the same day, go flat. Start flat.
6. Weights: each long is +1/12 and each short is -1/12 of NAV, so gross
   exposure is at most 1. Unfilled slots stay in cash.

Implementation notes
* rebalance "I" with bar "1Day" and a single "close" decision: at the close the
  session's daily bar is complete, so the last bar is day 2, the one before it
  day 1, and the bar four sessions before day 1 is row -6 (6 bars needed).
  A "close" decision fills at the next session's open, as the rules require.
* The position state is read from ctx.holdings (sign of the held weight).
* A bullish signal on an ETF already long (or bearish on one already short) is
  treated as "keep": the position is not reset to exactly 1/12, avoiding a
  pointless rebalancing trade (simplest reading of "set the position to long").
* Inside-body bearish harami: day 2 open < day 1 close and close > day 1 open.
* An ETF with any of its 6 needed bars missing (NaN) is left unchanged.
* Bullish and bearish signals cannot coincide (they need opposite trends), but
  rule 5's "go flat" case is implemented anyway.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["SPY", "QQQ", "IWM", "XLB", "XLE", "XLF",
            "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
SLOT = 1.0 / 12.0
LONG_BODY = 0.005
BARS_NEEDED = 6


def _signals(o: list[float], h: list[float], l: list[float], c: list[float]) -> tuple[bool, bool]:
    """Return (bullish, bearish) from the last 6 daily bars (oldest first)."""
    o1, h1, l1, c1 = o[-2], h[-2], l[-2], c[-2]
    o2, c2 = o[-1], c[-1]
    c_trend = c[-6]
    if o1 <= 0.0:
        return False, False
    long1 = abs(c1 - o1) / o1 >= LONG_BODY
    mid1 = (o1 + c1) / 2.0

    bullish = False
    if c1 < c_trend and c1 < o1 and long1 and c2 > o2:
        engulfing = o2 <= c1 and c2 >= o1
        piercing = o2 < l1 and mid1 < c2 < o1
        harami = o2 > c1 and c2 < o1
        bullish = engulfing or piercing or harami

    bearish = False
    if c1 > c_trend and c1 > o1 and long1 and c2 < o2:
        engulfing = o2 >= c1 and c2 <= o1
        dark_cloud = o2 > h1 and o1 < c2 < mid1
        harami = o2 < c1 and c2 > o1
        bearish = engulfing or dark_cloud or harami

    return bullish, bearish


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "I"
    lookback = 10
    decision_times = ["close"]
    bar = "1Day"
    fields = ["open", "high", "low", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if not ctx.is_close or len(prices) < BARS_NEEDED:
            return None
        window = prices.iloc[-BARS_NEEDED:]
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            out[t] = None
            try:
                o = [float(x) for x in window["open"][t]]
                h = [float(x) for x in window["high"][t]]
                l = [float(x) for x in window["low"][t]]
                c = [float(x) for x in window["close"][t]]
            except KeyError:
                continue
            if any(not math.isfinite(x) for x in o + h + l + c):
                continue

            bullish, bearish = _signals(o, h, l, c)
            current = float(ctx.holdings.get(t, 0.0))
            if bullish and bearish:
                if current != 0.0:
                    out[t] = 0.0
                    changed = True
            elif bullish:
                if current <= 0.0:
                    out[t] = SLOT
                    changed = True
            elif bearish:
                if current >= 0.0:
                    out[t] = -SLOT
                    changed = True
        return out if changed else None
