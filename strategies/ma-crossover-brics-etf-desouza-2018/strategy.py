"""Moving-average crossover on BRICS country ETFs.

Paper: de Souza, M. J. S., Ramos, D. G. F., Pena, M. G., Sobreiro, V. A. and
Kimura, H. (2018), "Examination of the profitability of technical analysis
based on moving average strategies in BRICS", Financial Innovation 4, 3.
doi:10.1186/s40854-018-0087-z

Rules (meta.json "rules"):
1. Universe: EWZ, INDA, FXI, EZA. Each gets a fixed slice of 25% of NAV.
2. Each session, compute the 20-session simple moving average (SMA) and the
   100-session SMA of each ETF's adjusted close, including the current close.
3. If SMA20 > SMA100, hold the ETF's 25% slice long. Otherwise the slice is
   cash (weight 0).
4. Long-only, no leverage, no shorting. Uninvested cash earns nothing.
5. Signals are evaluated daily and trades execute at the next session's close.
   The strategy is expected to be out of each ETF roughly 35-45% of the time.
6. An ETF with fewer than 100 sessions of history gets weight 0.

Implementation notes
* Ambiguity: "fixed slice of 25%" is read as "enter at 25% of NAV". While the
  signal stays on, the position is kept (value None) and drifts with its price
  rather than being trimmed back to 25% every session, which would add daily
  trading costs the rules do not call for. A slice is bought at 25% when the
  signal turns on (or when it is on and the ETF is not held, e.g. at the first
  decision) and sold to 0 when the signal turns off.
* The current position is read from ctx.holdings.
* SMAs use the last 20 and last 100 non-missing closes; an ETF with fewer than
  100 priced sessions in the window, or a NaN signal, gets weight 0.
* lookback = 120 sessions comfortably holds the 100 closes needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_SMA = 20
LONG_SMA = 100
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["EWZ", "INDA", "FXI", "EZA"]
    rebalance = "D"
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        out: dict[str, float | None] = {}
        for t in self.universe:
            closes = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            signal_on = False
            if len(closes) >= LONG_SMA:
                sma_short = float(closes.iloc[-SHORT_SMA:].mean())
                sma_long = float(closes.iloc[-LONG_SMA:].mean())
                signal_on = sma_short > sma_long  # False if either is NaN
            held = ctx.holdings.get(t, 0.0) > 0.0
            if signal_on:
                out[t] = None if held else SLICE
            else:
                out[t] = 0.0
        return out
