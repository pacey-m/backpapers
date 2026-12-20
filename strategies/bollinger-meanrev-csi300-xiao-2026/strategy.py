"""Bollinger band mean reversion on the CSI 300 (ASHR proxy).

Paper: Xiao, L. (肖丽恒) (2026), "Qualitative Comparison of Trend Following and
Mean Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return
in Different Market State", Finance & Economics. doi:10.61173/fe11342

Rules (meta.json "rules"):
1. Use daily adjusted closes of ASHR. Decide each session (daily rebalance);
   orders fill at the next close.
2. Compute the 20-session simple moving average (SMA20) and the 20-session
   sample standard deviation (SD20) of closes, including today's close.
3. Lower band = SMA20 - 2*SD20. Upper band = SMA20 + 2*SD20.
4. If flat and close < lower band: enter long with weight +1.0.
5. If flat and close > upper band: enter short with weight -1.0.
6. If long, exit to flat (weight 0) when close >= SMA20. If short, exit to flat
   when close <= SMA20. Otherwise keep the current position (no change).
7. Cash earns nothing. The strategy is expected to be flat roughly 70-80% of
   the time.

Implementation notes
* The current position is read from ctx.holdings (long if the ASHR weight is
  positive, short if negative, flat if absent or zero). The strategy starts flat.
* SD20 is the sample standard deviation (ddof=1) of the last 20 closes.
* An exit only goes to flat; it never flips to the opposite side on the same
  day (the simplest reading of rule 6). A new entry can fire at a later
  decision once the strategy is flat.
* With fewer than 20 valid closes, no signal is computed and nothing changes.
* Signals use daily closes only; days without an entry or exit return None so
  the position is held (and drifts) without being re-traded.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ASHR"
WINDOW = 20
NUM_SD = 2.0
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna().iloc[-WINDOW:]
        if len(closes) < WINDOW:
            return None
        sma = float(closes.mean())
        sd = float(closes.std(ddof=1))
        close = float(closes.iloc[-1])
        if not (math.isfinite(sma) and math.isfinite(sd) and math.isfinite(close)):
            return None

        held = float(ctx.holdings.get(TICKER, 0.0))
        if held > 0.0:
            return {TICKER: 0.0} if close >= sma else None
        if held < 0.0:
            return {TICKER: 0.0} if close <= sma else None

        lower = sma - NUM_SD * sd
        upper = sma + NUM_SD * sd
        if close < lower:
            return {TICKER: POSITION}
        if close > upper:
            return {TICKER: -POSITION}
        return None
