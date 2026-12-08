"""RSI oversold/overbought rule on MENA country ETFs.

Paper: Hemdan, M. M. (2026), "Testing Weak-Form Market Efficiency in MENA
Equity Markets: Evidence from Traditional Econometrics and Machine Learning
Approaches", Arado Business Journal. doi:10.64190/abj.2026.82

Rules (meta.json "rules"):
1. The universe is four ETFs: EIS, QAT, UAE, KSA. Each has a fixed slice of
   25% of NAV.
2. Each session, compute each ETF's 14-day RSI from its daily adjusted closes
   with Wilder smoothing. Smooth the average gain and the average loss with
   alpha = 1/14, starting from the simple average of the first 14 daily
   changes; an equivalent exponential mean with alpha = 1/14 over the available
   history is also acceptable. RSI = 100 - 100 / (1 + avg_gain / avg_loss).
3. Entry: if an ETF is not held and its RSI closes below 30, go long that ETF
   with its 25% slice.
4. Exit: if an ETF is held and its RSI closes above 70, sell the whole position
   and return the slice to cash.
5. Otherwise each ETF keeps its current state (held or in cash). There are no
   short positions, no stop-loss and no maximum holding period.
6. Uninvested slices stay in cash, which earns nothing. Total gross exposure
   never exceeds 100%.
7. A held position has a target weight of exactly 25% at each decision.

Implementation notes
* The held/not-held state comes from ctx.holdings (weight > 0 means held). At
  the first decision nothing is held, so an ETF is entered only when its
  current RSI is below 30.
* Wilder RSI: seeded with the simple average of the first 14 daily changes in
  the window, then avg = avg + (x - avg) / 14. lookback = 300 sessions, so the
  seed has long decayed by the decision date.
* avg_loss = 0 gives RSI 100; avg_gain = avg_loss = 0 gives RSI 50.
* An ETF with fewer than 15 valid closes gets no signal and keeps its state.
* Per rule 7, every held ETF is set back to exactly 25% at each daily decision
  (so drift is rebalanced daily); ETFs in cash get 0.
* Signals use daily closes only; trades execute at the engine's next close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_PERIOD = 14
OVERSOLD = 30.0
OVERBOUGHT = 70.0
SLICE = 0.25


def wilder_rsi(closes: pd.Series) -> float | None:
    """Wilder RSI of the last close, or None if there is too little history."""
    values = closes.dropna().to_numpy(dtype=float)
    if len(values) < RSI_PERIOD + 1:
        return None
    changes = np.diff(values)
    gains = np.clip(changes, 0.0, None)
    losses = np.clip(-changes, 0.0, None)
    avg_gain = float(gains[:RSI_PERIOD].mean())
    avg_loss = float(losses[:RSI_PERIOD].mean())
    for g, l in zip(gains[RSI_PERIOD:], losses[RSI_PERIOD:]):
        avg_gain += (float(g) - avg_gain) / RSI_PERIOD
        avg_loss += (float(l) - avg_loss) / RSI_PERIOD
    if avg_loss <= 0.0:
        return 50.0 if avg_gain <= 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["EIS", "QAT", "UAE", "KSA"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) > 0.0
            rsi = wilder_rsi(prices[t])
            if rsi is not None:
                if not held and rsi < OVERSOLD:
                    held = True
                elif held and rsi > OVERBOUGHT:
                    held = False
            out[t] = SLICE if held else 0.0
        return out
