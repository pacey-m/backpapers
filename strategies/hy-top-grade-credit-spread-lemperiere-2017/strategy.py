"""High-yield minus top-grade corporate bonds at constant risk.

Paper: Lempérière, Y., Deremble, C., Nguyen, T. T., Seager, P., Potters, M. and
Bouchaud, J. P. (2017), "Risk Premia: Asymmetric Tail Risks and Excess Returns",
Quantitative Finance 17(1), 1-14. arXiv:1409.7720

Rules (meta.json "rules"):
1. Hold two legs at all times: long HYG (high-yield US corporate bonds) and short
   QLTA (Aaa to A rated US corporate bonds, standing in for the AAA index), with
   the same dollar size w in each. There is no timing signal.
2. On each session, compute the unscaled spread's daily return as HYG's
   adjusted-close return minus QLTA's adjusted-close return, using all history up
   to and including that day.
3. Measure the spread's recent risk m as a 20-day exponential moving average
   (span 20, our choice of smoothing constant) of the absolute values of these
   daily spread returns. At least 20 returns are required; before that, hold
   nothing.
4. Set each leg's size inversely to that risk so the book runs at roughly constant
   volatility: w = min(1, 0.05 / (m * sqrt(pi/2) * sqrt(252))). The 5% annualised
   volatility target and the cap of 1 per leg (gross exposure at most 2) are our
   choices. Target weights are HYG = +w and QLTA = -w.
5. Recompute and rebalance every session (daily), trading at the next session's
   close. Capital not used by the two legs stays idle.

Implementation notes
* expanding = True: the average runs over every daily return since both ETFs are
  priced in the engine's history. lookback = 21 prices give the first 20 returns.
* The exponential average is the recursive form (adjust=False), started at the
  first spread return.
* Rows where either ETF's return is missing are dropped.
* If m is missing or not positive, both weights are zero.
* Fresh target weights are returned every session, with no no-trade band. The
  factor sqrt(pi/2) turns a mean absolute return into a standard deviation.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = "HYG"
SHORT_LEG = "QLTA"
EMA_SPAN = 20
MIN_RETURNS = 20
TARGET_VOL = 0.05
MAX_LEG = 1.0
SESSIONS_PER_YEAR = 252


class Strategy(BaseStrategy):
    universe = ["HYG", "QLTA"]
    rebalance = "D"
    lookback = MIN_RETURNS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {LONG_LEG: 0.0, SHORT_LEG: 0.0}
        returns = prices[[LONG_LEG, SHORT_LEG]].pct_change().dropna()
        if len(returns) < MIN_RETURNS:
            return flat
        spread = returns[LONG_LEG] - returns[SHORT_LEG]
        average = spread.abs().ewm(span=EMA_SPAN, adjust=False, min_periods=MIN_RETURNS).mean()
        m = float(average.iloc[-1])
        if not math.isfinite(m) or m <= 0.0:
            return flat
        annual_vol = m * math.sqrt(math.pi / 2.0) * math.sqrt(SESSIONS_PER_YEAR)
        size = min(MAX_LEG, TARGET_VOL / annual_vol)
        return {LONG_LEG: size, SHORT_LEG: -size}
