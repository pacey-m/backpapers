"""SuperMACD ignition rule extended to futures.

Paper: Chupp, R. (2026), "SuperMACD: Eliminating Oscillator Whipsaws via
Continuous Multi-Horizon Histogram Ignition", SSRN 7798579.
doi:10.2139/ssrn.7798579
The paper tests US stocks only. Applying the rule to futures is an extension.

Rules (meta.json "rules"):
1. Every session, for each of the 14 futures separately, use the daily
   settlement-based closes up to and including that day. Signals are computed at
   the close and traded at the next session's close. The choice of futures
   markets is ours; the paper applies the rule to US stocks.
2. Run five MACD engines with (fast, slow, signal) spans (4,10,4), (8,18,6),
   (12,26,9), (16,36,12) and (24,52,16). Each EMA is recursive with
   alpha = 2/(span+1), started at the first observation. For each engine,
   M = EMA_fast(price) - EMA_slow(price), S = EMA_signal(M) and histogram
   H = M - S.
3. Normalise each histogram as h = H / ATR14, using h = 0 if ATR14 is zero. Only
   closes are available, so ATR14 is Wilder's 14-period average (alpha = 1/14) of
   the absolute close-to-close price change (our choice, replacing the
   high-low-close true range).
4. For each engine compute the velocity d = h(today) - h(previous session), then
   take the position sign sgn(h) and the velocity sign sgn(d), each equal to +1,
   -1 or 0.
5. The ignition score is I = sum over engines of
   w_k * (0.40 * sgn(h_k) + 0.60 * sgn(d_k)), with
   w = (0.15, 0.20, 0.30, 0.20, 0.15) for engines 1 to 5.
6. A long trigger occurs when I >= 0.70 and d > 0 for all of engines 1, 2 and 3.
   A short trigger occurs when I <= -0.70 and d < 0 for all of engines 1, 2 and 3.
7. Each future has a state of +1, -1 or 0, starting at 0 and updated session by
   session in this order. A long trigger sets +1. Otherwise a short trigger sets
   -1. Otherwise a +1 state returns to 0 if I < 0.15, and a -1 state returns to 0
   if I > -0.15. Otherwise the state is unchanged.
8. Each future with a non-zero state gets a weight of state / N, where N is the
   number of futures with a non-zero state that day, so longs and shorts are
   equally sized and gross notional exposure is 100% of NAV (the 100% level is our
   choice). If N = 0, all weights are zero.

Implementation notes
* Each call recomputes the EMAs, ATR and state machine from the start of the
  history window (lookback = 300 sessions), with the state starting at 0 there.
  The influence of the starting values is negligible after that many sessions.
* I is rounded to 10 decimals before the threshold comparisons, to avoid
  floating-point errors at the boundaries.
* Data guard: a market is computed on its non-missing closes. It has state 0 (and
  is not counted in N) if it has no price on the decision date or fewer than 60
  closes in the window.
* Full target weights are returned every session, so open positions are reset to
  state / N daily.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ENGINES = ((4, 10, 4), (8, 18, 6), (12, 26, 9), (16, 36, 12), (24, 52, 16))
ENGINE_WEIGHTS = (0.15, 0.20, 0.30, 0.20, 0.15)
LEVEL_WEIGHT = 0.40
VELOCITY_WEIGHT = 0.60
TRIGGER_ENGINES = 3
ENTRY_SCORE = 0.70
EXIT_SCORE = 0.15
ATR_PERIOD = 14
MIN_OBS = 60


def _state(close: pd.Series) -> int:
    """State (+1, -1 or 0) of one market after the last row of ``close``."""
    atr = close.diff().abs().ewm(alpha=1.0 / ATR_PERIOD, adjust=False).mean()
    score = np.zeros(len(close))
    rising = np.ones(len(close), dtype=bool)
    falling = np.ones(len(close), dtype=bool)

    for k, ((fast, slow, signal), weight) in enumerate(zip(ENGINES, ENGINE_WEIGHTS)):
        macd = (
            close.ewm(span=fast, adjust=False).mean()
            - close.ewm(span=slow, adjust=False).mean()
        )
        hist = macd - macd.ewm(span=signal, adjust=False).mean()
        h = (hist / atr.where(atr > 0.0)).fillna(0.0)
        velocity = h.diff().fillna(0.0).to_numpy()
        score += weight * (
            LEVEL_WEIGHT * np.sign(h.to_numpy()) + VELOCITY_WEIGHT * np.sign(velocity)
        )
        if k < TRIGGER_ENGINES:
            rising &= velocity > 0.0
            falling &= velocity < 0.0

    score = np.round(score, 10)
    long_trigger = (score >= ENTRY_SCORE) & rising
    short_trigger = (score <= -ENTRY_SCORE) & falling

    state = 0
    for value, go_long, go_short in zip(score, long_trigger, short_trigger):
        if go_long:
            state = 1
        elif go_short:
            state = -1
        elif (state == 1 and value < EXIT_SCORE) or (state == -1 and value > -EXIT_SCORE):
            state = 0
    return state


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        states: dict[str, int] = {}
        for ticker in self.universe:
            close = prices[ticker].dropna()
            priced_today = bool(pd.notna(prices[ticker].iloc[-1]))
            states[ticker] = _state(close) if priced_today and len(close) >= MIN_OBS else 0

        active = sum(1 for state in states.values() if state != 0)
        return {t: (float(s) / active if s != 0 else 0.0) for t, s in states.items()}
