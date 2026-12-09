"""Candle Acceleration: volume-weighted candle impulse on 30-minute bars.

Paper: Khoong, W. H. (2026), "Novel Physics-Inspired Trading Signals from OHLCV
Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume
Propulsion", arXiv:2612.08094.

Rules (meta.json "rules"):
1. Universe: AAPL, AMZN, META, NFLX, NVDA, TSLA. Each stock has its own fixed
   slice of 1/6 of NAV and is traded independently; an inactive slice is held
   in cash (no interest).
2. Data: 30-minute bars of regular US hours (09:30-16:00 ET), each with open O,
   high, low, close C and volume V. The bar series is continuous across days:
   the bar before the first bar of a day is the previous session's last bar
   (15:30-16:00).
3. Decision times: at the end of every 30-minute bar, i.e. 10:00, 10:30, 11:00,
   ..., 15:30 and 'close' (16:00). Orders fill one minute later; a decision at
   the close fills at the next session's open.
4. At each decision time, t is the bar that just completed. Define the impulse
   Q = V * (C - O) for each bar.
5. Feature: a_t = Q_{t-1} / |Q_{t-2}|. This uses the two bars before the bar
   that just completed. If |Q_{t-2}| = 0, or any of the needed bars is missing,
   the feature is undefined.
6. Up-close condition: U_t = 1 if C_t > C_{t-1}, else 0.
7. If the feature is undefined: return no change (keep the current state of
   that stock).
8. If the feature is defined and a_t >= K with K = 1.0 (which implies a_t > 0)
   and U_t = 1: target weight for that stock = 1/6 (enter, or stay long if
   already long).
9. If the feature is defined and any of these conditions fails: target weight
   for that stock = 0 (exit, or stay flat).
10. Stop-loss: while long, if the latest bar close is at or below 90% of the
    position's entry price, set the weight to 0, overriding the signal at that
    decision.
11. No shorting and no leverage: gross exposure is at most 1.

Implementation notes
* bar = "30Min" with fields open, close, volume (high/low are not used by the
  rules). The engine's bars are indexed by end time and only completed bars are
  passed in, so the last row is bar t, and rows -2 and -3 are t-1 and t-2. The
  window is continuous across sessions, so on the first bars of a day t-1 and
  t-2 come from the previous session, as rule 2 requires.
* Decision times are the bar ends 10:00 ... 15:30 plus "close" (which sees the
  15:30-16:00 bar and fills at the next open). On early-close days the clock
  times after the close are skipped by the engine; "close" still runs.
* "Stay long if already long" is implemented as keeping the existing position
  (value None) rather than re-sending 1/6, so a held slice is not re-traded at
  every bar to undo its price drift. Entry always sets exactly 1/6. Because
  held slices drift, gross exposure can sit slightly above 1 while every slice
  is long; no new leverage is ever added.
* The stop-loss is close-based (checked on the latest 30-minute bar close at
  each decision) and uses the engine's recorded entry price. It applies whenever
  the stock is held, including when the feature is undefined.
* A NaN in any needed bar, fewer than three bars, or a zero denominator makes
  the feature undefined: no change for that stock (flat stays flat).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "TSLA"]
SLICE = 1.0 / 6.0
K = 1.0
STOP_FRACTION = 0.90


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "I"
    decision_times = [
        "10:00", "10:30", "11:00", "11:30", "12:00", "12:30",
        "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "close",
    ]
    bar = "30Min"
    fields = ["open", "close", "volume"]
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) > 0.0
            o = prices["open"][t].iloc[-3:]
            c = prices["close"][t].iloc[-3:]
            v = prices["volume"][t].iloc[-3:]

            # Stop-loss (close-based) overrides the signal.
            if held and len(c) > 0:
                last_close = float(c.iloc[-1])
                entry = ctx.entry_price.get(t)
                if (entry is not None and math.isfinite(last_close)
                        and last_close <= STOP_FRACTION * float(entry)):
                    out[t] = 0.0
                    continue

            if len(c) < 3:
                out[t] = None
                continue
            vals = [float(x) for x in (*o, *c, *v)]
            if not all(math.isfinite(x) for x in vals):
                out[t] = None
                continue

            q = [float(v.iloc[i]) * (float(c.iloc[i]) - float(o.iloc[i])) for i in range(3)]
            q_t2, q_t1 = q[0], q[1]
            if abs(q_t2) == 0.0:
                out[t] = None
                continue

            a_t = q_t1 / abs(q_t2)
            up = float(c.iloc[-1]) > float(c.iloc[-2])
            if a_t >= K and up:
                out[t] = None if held else SLICE
            else:
                out[t] = 0.0
        return out
