"""Jump contagion timing across equity regions.

Paper: Aït-Sahalia, Y. and Hurd, T. R. (2016), "Portfolio Choice in Markets with
Contagion", Journal of Financial Econometrics. doi:10.1093/jjfinec/nbv024

Rules (meta.json "rules"):
1. Universe: SPY, EFA and EEM. The function runs every session and uses daily
   simple returns of adjusted closes up to and including the decision date.
2. Jump indicator: for each ETF and session t, a down jump occurs (I = 1,
   otherwise 0) if the return on t is below -2.5 times the sample standard
   deviation of that ETF's 60 returns ending on t-1.
3. Estimation window: the last 500 sessions, ending on the decision date. For
   each ETF i compute m_i = number of down jumps / 500 (average daily jump
   frequency), J_i = mean absolute return on its jump sessions, and s_i = sample
   standard deviation of its daily returns.
4. Recent jump activity: with d = 2^(-1/20) (20-session half-life),
   E_i = sum over k = 0..499 of (1 - d) * d^k * I_i at k sessions before the
   decision date (k = 0 is the decision date).
5. Mutually exciting intensity: lambda_i = 0.2 * m_i + 0.4 * E_i
   + 0.2 * (sum of E_j over the other two ETFs).
6. Assumed daily risk premium at average intensity: p_i = 0.4 * s_i / sqrt(252),
   which corresponds to an annual Sharpe ratio of 0.4.
7. Position score: q_i = 1 - (lambda_i - m_i) * J_i / p_i. Clip q_i to [-1, 1],
   then round to the nearest 0.25. If an ETF has no down jump in the window,
   q_i = 1.
8. Target weight of each ETF = q_i / 3. Gross exposure is at most 1. Unused
   capital stays in cash and earns nothing.
9. The target weights are returned every session, so positions change only when a
   rounded score changes (apart from restoring drift).

Implementation notes
* 560 returns (561 closes) are needed: the 500-session window plus 60 returns for
  the first session's jump threshold. With less history all weights are zero.
* Standard deviations use ddof=1. The threshold excludes the current return.
* An ETF with missing data in the window, or with s_i = 0, gets weight 0. An ETF
  with missing data also adds no excitation to the others.
* Rounding is round(q * 4) / 4, applied after clipping.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
JUMP_THRESHOLD = 2.5
EST_WINDOW = 500
RETURNS_NEEDED = EST_WINDOW + VOL_WINDOW
DECAY = 2.0 ** (-1.0 / 20.0)
BASELINE_SHARE = 0.2
OWN_EXCITATION = 0.4
CROSS_EXCITATION = 0.2
ASSUMED_SHARPE = 0.4
SESSIONS_PER_YEAR = 252
SCORE_STEPS = 4
N_SLICES = 3


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM"]
    rebalance = "D"
    lookback = RETURNS_NEEDED + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if len(prices) < RETURNS_NEEDED + 1:
            return target

        closes = prices[self.universe].iloc[-(RETURNS_NEEDED + 1):]
        returns = closes.pct_change().iloc[1:]
        trailing_std = returns.rolling(VOL_WINDOW).std().shift(1)
        jumps = returns < -JUMP_THRESHOLD * trailing_std

        window_returns = returns.iloc[-EST_WINDOW:]
        window_jumps = jumps.iloc[-EST_WINDOW:]
        complete = closes.notna().all()

        # Oldest row first, so the decision date (last row) has k = 0.
        kernel = (1.0 - DECAY) * DECAY ** np.arange(EST_WINDOW - 1, -1, -1)
        excitation = {
            t: float((kernel * window_jumps[t].to_numpy(dtype=float)).sum()) if complete[t] else 0.0
            for t in self.universe
        }
        total_excitation = sum(excitation.values())

        for t in self.universe:
            if not complete[t]:
                continue
            daily = window_returns[t]
            daily_std = float(daily.std())
            if not daily_std > 0.0:
                continue

            jump_returns = daily[window_jumps[t]]
            if len(jump_returns) == 0:
                score = 1.0
            else:
                frequency = len(jump_returns) / EST_WINDOW
                jump_size = float(jump_returns.abs().mean())
                intensity = (
                    BASELINE_SHARE * frequency
                    + OWN_EXCITATION * excitation[t]
                    + CROSS_EXCITATION * (total_excitation - excitation[t])
                )
                premium = ASSUMED_SHARPE * daily_std / math.sqrt(SESSIONS_PER_YEAR)
                score = 1.0 - (intensity - frequency) * jump_size / premium
                score = min(max(score, -1.0), 1.0)
                score = round(score * SCORE_STEPS) / SCORE_STEPS

            target[t] = float(score / N_SLICES)

        return target
