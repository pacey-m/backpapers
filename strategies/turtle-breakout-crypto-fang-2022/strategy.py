"""Turtle-style channel breakout on a crypto basket.

Paper: Fang, F., Ventre, C., Basios, M., Kanthan, L., Martinez-Rego, D., Wu, F.
and Li, L. (2022), "Cryptocurrency trading: a comprehensive survey",
Financial Innovation 8, 13. doi:10.1186/s40854-021-00321-6

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, LTC-USD, XRP-USD, BCH-USD, XLM-USD. Decide every
   UTC day at the close. Each coin is treated independently and is long or flat
   only.
2. Entry: if a coin is flat and today's close is strictly above the highest
   close of the previous 20 days (excluding today), mark it as long.
3. Exit: if a coin is long and today's close is strictly below the lowest close
   of the previous 10 days (excluding today), mark it as flat. Otherwise keep
   its state unchanged, so the position is held through days without a signal.
4. Sizing: for each long coin, compute sigma = standard deviation of daily
   simple returns over the last 20 days. Its weight is min(1/6, 0.01/sigma).
   Flat coins get weight 0.
5. Weights are fractions of NAV and the total is at most 1. The remainder is
   held in cash (earning nothing). No shorts and no leverage.
6. The strategy is expected to be fully in cash a large part of the time
   (roughly 40-60%, mainly in bear markets).
7. A coin with fewer than 21 days of history stays flat.

Implementation notes
* The long/flat state of each coin is read from ``ctx.holdings`` (held = long),
  so no state is kept between calls and no history needs replaying. At the
  first decision every coin starts flat and enters only on a fresh breakout.
* Sizing is computed on the entry day (sigma of the 20 daily returns ending
  that day, sample standard deviation) and the position is then kept untouched
  (``None``) until the exit signal; it is not re-sized daily. This is the
  simplest reading of rule 4 for an entry/exit system and avoids daily
  rebalancing costs. Held positions drift with price, but each starts at most
  1/6, so the total stays near or below 1.
* If sigma is zero the weight is the 1/6 cap.
* If an entry order has not yet executed by the next decision and the breakout
  still holds, the same target is sent again (it only re-targets, not doubles).
* Returns ``None`` when no coin enters or exits; held coins without a signal
  are passed as ``None`` so they are kept.
* Signals use daily closes only (24:00 UTC), as the rules specify.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_DAYS = 20
EXIT_DAYS = 10
VOL_DAYS = 20
MIN_HISTORY = 21
MAX_WEIGHT = 1.0 / 6.0
RISK_PER_COIN = 0.01


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD", "XLM-USD"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) > 0.0
            s = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            if len(s) < MIN_HISTORY:
                if held:
                    out[t] = 0.0
                    changed = True
                continue
            close = float(s.iloc[-1])
            prev = s.iloc[:-1]
            if held:
                if close < float(prev.iloc[-EXIT_DAYS:].min()):
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
            elif close > float(prev.iloc[-ENTRY_DAYS:].max()):
                sigma = float(s.pct_change().iloc[-VOL_DAYS:].std())
                if math.isfinite(sigma) and sigma > 0.0:
                    w = min(MAX_WEIGHT, RISK_PER_COIN / sigma)
                else:
                    w = MAX_WEIGHT
                out[t] = float(w)
                changed = True
        return out if changed else None
