"""Macro-analogue timing on cross-asset futures.

Paper: Sajadi, S. M. A., Barak, S. and Fereydooni, A. (2026), "Online Portfolio
Selection Using Macroeconomic Pattern Matching", Journal of Economic Dynamics
and Control. doi:10.1016/j.jedc.2026.105480

Rules (meta.json "rules"):
1. Decide on the last session of each month. All returns are computed from
   back-adjusted futures closes as price ratios, using only data up to and
   including the decision date.
2. Macro state on a session s: the five trailing 21-session returns (close on s
   divided by close 21 sessions earlier, minus 1) of ZN=F (interest rates),
   CL=F (oil), GC=F (gold), 6E=F (euro) and 6J=F (yen).
3. Standardise each of the five state variables by subtracting its mean and
   dividing by its standard deviation, both computed over all sessions in the
   available history window (up to about 700 sessions, ending at the decision
   date) on which all five values exist.
4. Candidate past sessions are those with a complete macro state that lie at
   least 21 sessions before the decision date, so that their following
   21-session return is fully known. If there are fewer than 250 candidates,
   hold no positions.
5. Compute the Euclidean distance between today's standardised state and each
   candidate's standardised state, and select the 50 candidates with the
   smallest distance (the analogues). Analogues may be adjacent or overlapping
   in time.
6. For each of the eight futures, average over the 50 analogues its return over
   the following 21 sessions (close 21 sessions after the analogue divided by
   the close on the analogue, minus 1). The signal is +1 if the average is
   positive, -1 if negative and 0 if exactly zero.
7. Estimate each future's annualised volatility as the standard deviation of its
   last 63 daily returns times the square root of 252.
8. Set each future's weight (notional as a fraction of NAV) to
   signal x (0.20 / volatility) / 8. A future with missing or zero volatility,
   or with no valid analogue returns, gets weight 0.
9. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so that it equals 2. Hold the positions until the next
   month-end.

Implementation notes
* lookback = 700 sessions is the history window of rule 3.
* The standard deviations are sample standard deviations (ddof = 1).
* Candidates are row positions i <= t - 21, where t is the last row.
* Distance ties go to the more recent session.
* A market's analogue average uses the analogues with a valid forward return.
* If today's state is incomplete or a state variable has zero standard
  deviation, all weights are zero.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STATE_TICKERS = ["ZN=F", "CL=F", "GC=F", "6E=F", "6J=F"]
RETURN_DAYS = 21
MIN_CANDIDATES = 250
N_ANALOGUES = 50
VOL_DAYS = 63
ANNUAL_DAYS = 252
TARGET_VOL = 0.20
N_MARKETS = 8
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        closes = prices[self.universe]

        # Macro state: trailing 21-session returns of the five state markets.
        state = closes[STATE_TICKERS] / closes[STATE_TICKERS].shift(RETURN_DAYS) - 1.0
        state = state.replace([np.inf, -np.inf], np.nan)
        complete = state.notna().all(axis=1).to_numpy()

        # Complete states at least 21 sessions before the decision date.
        candidates = np.flatnonzero(complete[:-RETURN_DAYS])
        if len(candidates) < MIN_CANDIDATES or not complete[-1]:
            return flat

        values = state.to_numpy()
        history = values[complete]
        mean = history.mean(axis=0)
        std = history.std(axis=0, ddof=1)
        if not np.all(std > 0.0):
            return flat
        z = (values - mean) / std

        # Most recent first, so that a stable sort breaks ties by recency.
        recent_first = candidates[::-1]
        distance = np.sqrt(((z[recent_first] - z[-1]) ** 2).sum(axis=1))
        analogues = recent_first[np.argsort(distance, kind="stable")[:N_ANALOGUES]]

        # Every analogue's forward window ends on or before the decision date.
        forward = closes.shift(-RETURN_DAYS) / closes - 1.0
        forward = forward.replace([np.inf, -np.inf], np.nan)
        average = forward.iloc[analogues].mean()

        daily = closes / closes.shift(1) - 1.0
        daily = daily.replace([np.inf, -np.inf], np.nan)
        vol = daily.iloc[-VOL_DAYS:].std() * math.sqrt(ANNUAL_DAYS)

        result = dict(flat)
        for ticker in self.universe:
            expected = float(average[ticker])
            sigma = float(vol[ticker])
            if not math.isfinite(expected) or not math.isfinite(sigma) or sigma <= 0.0:
                continue
            signal = float(np.sign(expected))
            result[ticker] = signal * (TARGET_VOL / sigma) / N_MARKETS

        gross = sum(abs(w) for w in result.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            result = {t: w * scale for t, w in result.items()}
        return result
