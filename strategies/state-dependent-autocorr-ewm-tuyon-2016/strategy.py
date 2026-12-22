"""Market-state-dependent weekly momentum/reversal on Malaysia (EWM).

Paper: Tuyon, J. and Ahmad, Z. (2016), "Behavioural finance perspectives on
Malaysian stock market efficiency", Borsa Istanbul Review.
doi:10.1016/j.bir.2016.01.001

Rules (meta.json "rules"):
1. Decide on the last session of each week using EWM adjusted closes.
2. Market state: bull if the close is above its 200-session simple moving
   average, bear otherwise. Without 200 sessions of history, stay in cash.
3. Weekly signal: r = the close-to-close return over the last 5 sessions.
4. Bull state: hold +100% EWM if r > 0 (momentum), else hold cash.
5. Bear state: hold +100% EWM if r < 0 (reversal bounce), else hold cash.
6. No shorts and no leverage. Uninvested capital stays in cash earning
   nothing. The strategy is expected to be out of the market roughly 40-50%
   of the time.

Implementation notes
* The 200-session SMA includes the decision date's close (the last 200 rows).
  A close exactly equal to the SMA counts as bear ("bear otherwise").
* r = close[t] / close[t-5] - 1 (needs 6 rows). r == 0 means cash in either state.
* Fewer than 200 valid closes in the window means cash (weight 0).
* The rule is a weekly schedule, so the target weight (1.0 or 0.0) is returned
  at every weekly decision; an unchanged target trades nothing.
* lookback = 260 sessions, comfortably more than the 200 needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWM"
SMA_WINDOW = 200
SIGNAL_SESSIONS = 5
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if len(close) < SMA_WINDOW or len(close) < SIGNAL_SESSIONS + 1:
            return {TICKER: 0.0}

        last = float(close.iloc[-1])
        sma = float(close.iloc[-SMA_WINDOW:].mean())
        past = float(close.iloc[-1 - SIGNAL_SESSIONS])
        if not (math.isfinite(last) and math.isfinite(sma) and math.isfinite(past)) or past <= 0.0:
            return {TICKER: 0.0}

        r = last / past - 1.0
        bull = last > sma
        if bull:
            invested = r > 0.0
        else:
            invested = r < 0.0
        return {TICKER: WEIGHT if invested else 0.0}
