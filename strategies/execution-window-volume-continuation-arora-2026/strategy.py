"""Execution-window abnormal-volume continuation.

Paper: Arora, A. and Duvvuri, V. (2026), "Candidate Execution-Time Windows and
Intraday Market Microstructure: Evidence from High-frequency Volume, Machine
Learning, and Trading Tests", SSRN. doi:10.2139/ssrn.7685372

Rules (meta.json "rules"):
1. Instruments: SPY, QQQ, AAPL, TSLA, NVDA, GME, AMC. Use 30-minute bars from
   regular hours. Decisions happen at 10:00 and 11:00 US Eastern; orders fill
   one minute later.
2. At the 10:00 decision, for each instrument take the 09:30-10:00 bar. Compute
   its volume ratio as that bar's volume divided by the average volume of the
   same 09:30-10:00 bar over the previous 20 sessions.
3. Compute the window return as the bar's close divided by its open, minus 1.
4. If the volume ratio is above 1.5 the instrument is triggered. Go long if the
   window return is positive and short if it is negative. Ignore an instrument
   with a zero return.
5. Give each triggered instrument weight +/- 1/7 of NAV, so gross exposure is
   at most 1. Non-triggered instruments get weight 0 and the rest is cash.
6. At the 11:00 decision, set all weights to 0. Positions are never held
   overnight, and no stops are used.

Implementation notes
* Bars are indexed by their END time, so the 09:30-10:00 bar is the bar ending
  at 10:00; at the 10:00 decision it is the last row of ``prices``.
* An instrument with fewer than 20 prior sessions of a priced 09:30-10:00 bar
  in the window (or a missing/zero bar today, or a zero average) is skipped.
* lookback = 300 thirty-minute bars covers today's first bar plus at least the
  20 previous full sessions (13 bars each).
* At 11:00 the strategy returns {} (flat) only if something is held; otherwise
  it returns None so nothing is traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

AVG_SESSIONS = 20
VOLUME_THRESHOLD = 1.5
WEIGHT = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "AAPL", "TSLA", "NVDA", "GME", "AMC"]
    rebalance = "I"
    decision_times = ["10:00", "11:00"]
    bar = "30Min"
    fields = ["open", "close", "volume"]
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.time is None:
            return None
        if ctx.time.hour != 10:
            # 11:00 decision: flatten everything.
            return {} if ctx.holdings else None

        idx = prices.index
        if len(idx) == 0:
            return None
        # The 09:30-10:00 bar of each session is the bar ending at 10:00.
        first_mask = (idx.hour == 10) & (idx.minute == 0)
        last_ts = idx[-1]
        if not (first_mask[-1] and last_ts.normalize() == ctx.time.normalize()):
            return None  # today's opening bar is not available

        opens = prices["open"].loc[first_mask]
        closes = prices["close"].loc[first_mask]
        volumes = prices["volume"].loc[first_mask]

        out: dict[str, float] = {}
        for t in self.universe:
            weight = 0.0
            if t in volumes.columns:
                vol_today = volumes[t].iloc[-1]
                prior = volumes[t].iloc[:-1].tail(AVG_SESSIONS)
                o = opens[t].iloc[-1]
                c = closes[t].iloc[-1]
                if (
                    len(prior) == AVG_SESSIONS
                    and int(prior.notna().sum()) == AVG_SESSIONS
                    and pd.notna(vol_today)
                    and pd.notna(o)
                    and pd.notna(c)
                    and o > 0
                ):
                    avg = float(prior.mean())
                    if avg > 0:
                        ratio = float(vol_today) / avg
                        ret = float(c) / float(o) - 1.0
                        if ratio > VOLUME_THRESHOLD and ret != 0.0:
                            weight = WEIGHT if ret > 0 else -WEIGHT
            out[t] = float(weight)
        return out
