"""EMA 12/26 crossover on major currency futures and gold.

Paper: Коновалова, М.Е., Кузьмина, О.Ю., Лоторева, Н. Н., Кшнякина, М. С. and
Слесаренко, Е.В. (2026), "Evaluating the Effectiveness of Speculative Strategies
Used by Retail Investors in the Forex Market", Economics and Innovation
Management 4(39), 66-75. doi:10.26730/2587-5574-2026-4-66-75

Rules (meta.json "rules"):
1. Trade eight markets, matching the paper's seven US-dollar currency pairs and
   gold: 6E=F (EUR/USD), 6B=F (GBP/USD), 6J=F (USD/JPY), 6C=F (USD/CAD),
   6A=F (AUD/USD), 6S=F (USD/CHF), 6N=F (NZD/USD) and GC=F (XAU/USD).
2. For each market, compute two exponential moving averages of its daily closes:
   a fast one with period 12 and a slow one with period 26. Each uses the
   recursive form with smoothing factor 2/(period+1), started at the first close
   of the available history window (our choice of initialisation).
3. Evaluate the signal on every session's close using daily bars, and trade any
   change at the next session's close.
4. Hold a long position in a future while its 12-period average is above its
   26-period average, and a short position while it is below, reversing when the
   averages cross. There is no stop-loss, take-profit or other filter, so each
   market is practically always long or short (our choice of exit and reversal).
   For 6J=F, 6C=F and 6S=F the future is quoted as US dollars per foreign unit,
   so a long future is a short position in the paper's pair.
5. Give each of the eight markets the same notional weight of 1/8 of NAV,
   positive or negative according to its signal, for gross exposure of at most 1
   with no volatility scaling (our choice).

Implementation notes
* The signal and the position are both on the futures price; no sign is flipped
  for 6J, 6C or 6S. Only the sign of the EMA difference is used, never the price
  level.
* Each average is pandas ewm(span=N, adjust=False) over the market's non-missing
  closes in the window of at most 260 sessions.
* A market needs at least 100 closes in the window (EMA warm-up); otherwise its
  weight is 0. Exactly equal averages also give weight 0. An unused share is not
  redistributed.
* The full target is returned every session, so each position is held at 1/8 of
  NAV: besides reversals, small trades offset the drift in weights.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
MIN_CLOSES = 100
SLICE = 1.0 / 8.0


class Strategy(BaseStrategy):
    universe = ["6E=F", "6B=F", "6J=F", "6C=F", "6A=F", "6S=F", "6N=F", "GC=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            if len(closes) < MIN_CLOSES:
                target[ticker] = 0.0
                continue
            fast = float(closes.ewm(span=FAST_SPAN, adjust=False).mean().iloc[-1])
            slow = float(closes.ewm(span=SLOW_SPAN, adjust=False).mean().iloc[-1])
            if fast > slow:
                target[ticker] = SLICE
            elif fast < slow:
                target[ticker] = -SLICE
            else:
                target[ticker] = 0.0
        return target
