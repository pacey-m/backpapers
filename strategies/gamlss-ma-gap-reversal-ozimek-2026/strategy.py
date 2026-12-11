"""Short-vs-long mean return gap reversal entry on SPY (GAMLSS proxy).

Paper: Ozimek, K. (2026), "Performance as a Path: Function-on-Scalar and
Scalar-on-Function Regression for Comparing Trading-Strategy Backtest Paths",
arXiv:2612.13072 (illustrative entry rule, Strategy A).

Rules (meta.json "rules"):
1. Signal series: daily log returns of ^GSPC, r_t = ln(P_t / P_{t-1}), from
   adjusted closes.
2. On each session t compute the gap D_t = (mean of the last 5 daily log
   returns, including r_t) minus (mean of the last 20 daily log returns,
   including r_t).
3. Threshold: the median of D over the trailing 500 sessions up to and
   including t (this stands in for the paper's training-calibrated median
   threshold on the model's entry probability).
4. Entry signal on day t: D_t < threshold_t (a low gap, i.e. recent short-term
   weakness, means a high model entry probability).
5. Position state machine, evaluated at each daily close. If currently flat and
   the entry signal is on, set SPY weight to 1.0 (100% of NAV, long). If flat
   and the signal is off, stay at weight 0.
6. Holding: once a position starts, hold it for exactly 5 sessions with no
   early exit, ignoring the signal in between.
7. At the end of each 5-session holding period, re-check the entry signal on
   that same day. If it is on, keep SPY at 1.0 and a new 5-session holding
   period begins from that day. If it is off, set SPY to 0.
8. Only one position at a time; no shorting, no leverage. Capital not invested
   in SPY stays in cash, which earns nothing. ^GSPC weight is always 0.
9. Decisions are made at the close of day t and executed at the next session's
   close (engine convention).

Implementation notes
* The current position is read from ctx.holdings. A renewal (rule 7) is not a
  trade, so the engine's entry date stays put; holding periods are therefore
  counted as ctx.sessions_held("SPY", prices) (0 on the fill session). Every
  positive multiple of 5 is the end of a holding period, where the signal is
  re-checked; on any other day while long the strategy returns None (no change).
  The exit order placed at that check fills at the next close (rule 9).
* sessions_held is capped at the window length (520), so a run of more than
  ~100 consecutive renewals would lose the 5-session phase; this is not
  expected in practice.
* Before 500 gap values exist, the threshold is the median of the available
  gap values, provided at least 60 exist; otherwise the signal is off (flat).
* ^GSPC is forward-filled at most 1 session; a missing gap value means no
  entry signal.
* lookback = 520 rows: 20 returns for the first gap plus 500 gap values.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT = 5
LONG = 20
MEDIAN_WINDOW = 500
MIN_GAPS = 60
HOLD = 5
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC"]
    rebalance = "D"
    lookback = 520

    def _signal(self, prices: pd.DataFrame) -> bool:
        index = prices["^GSPC"].ffill(limit=1)
        r = np.log(index / index.shift(1))
        gap = r.rolling(SHORT).mean() - r.rolling(LONG).mean()
        d_today = gap.iloc[-1]
        if not np.isfinite(d_today):
            return False
        history = gap.iloc[-MEDIAN_WINDOW:].dropna()
        if len(history) < MIN_GAPS:
            return False
        return bool(d_today < float(history.median()))

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        long_now = ctx.holdings.get("SPY", 0.0) > 0.0
        if not long_now:
            if self._signal(prices):
                return {"SPY": WEIGHT, "^GSPC": 0.0}
            return None
        held = ctx.sessions_held("SPY", prices)
        if held <= 0 or held % HOLD != 0:
            return None
        if self._signal(prices):
            return None
        return {"SPY": 0.0, "^GSPC": 0.0}
