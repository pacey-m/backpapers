"""Bollinger band mean reversion on US equity index futures.

Paper: 肖丽恒 (2026), "Qualitative Comparison of Trend Following and Mean
Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in
Different Market State", Finance & Economics. doi:10.61173/fe11342

Rules (meta.json "rules"):
1. Each day, for each of the four futures, compute the 20-day simple moving
   average (SMA20) and the sample standard deviation of the last 20 daily
   closes, using back-adjusted prices. Upper band = SMA20 + 2*std; lower
   band = SMA20 - 2*std.
2. Entry long: if flat and the close is below the lower band, go long that
   future. Entry short: if flat and the close is above the upper band, go short.
3. Exit: a long position is closed when the close is at or above SMA20. A short
   position is closed when the close is at or below SMA20. Otherwise return no
   change and hold.
4. Each instrument has a slot of 25% of NAV. A position in an instrument has
   weight +0.25 (long) or -0.25 (short). A flat instrument has weight 0. Total
   gross exposure is therefore at most 100%, and the rest is cash.
5. Decisions use the close of day t, and trades fill at the next session's
   close. Daily rebalancing. The strategy is expected to be flat much of the
   time.

Implementation notes
* Position state (long / short / flat) is read from ctx.holdings by the sign of
  the held weight; on the first decision everything is flat.
* Back-adjustment scales earlier price levels, so close, SMA and bands are all
  on the same adjusted basis and the comparisons are unaffected.
* Sample standard deviation (ddof=1). An instrument with fewer than 20 closes
  is left unchanged (None).
* A held position is kept with None (no rebalancing back to 25% as it drifts);
  a flat instrument with no signal is also returned as None (stays flat).
  If nothing fires for any instrument the method returns None.
* Signals are checked on daily closes only. An entry signal on a day when the
  previous day's order has not yet filled re-sends the same target weight.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
N_STD = 2.0
SLOT = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            closes = prices[t].dropna().iloc[-WINDOW:]
            if len(closes) < WINDOW:
                out[t] = None
                continue
            close = float(closes.iloc[-1])
            sma = float(closes.mean())
            std = float(closes.std(ddof=1))
            held = float(ctx.holdings.get(t, 0.0))

            target: float | None = None
            if held > 0.0:
                if close >= sma:
                    target = 0.0
            elif held < 0.0:
                if close <= sma:
                    target = 0.0
            else:
                if close < sma - N_STD * std:
                    target = SLOT
                elif close > sma + N_STD * std:
                    target = -SLOT

            out[t] = target
            if target is not None:
                changed = True

        return out if changed else None
