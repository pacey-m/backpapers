"""Macro dashboard pair trades for tactical asset allocation.

Paper: Clewell, D., Faulkner-MacDonagh, C., Giroux, D., Page, S. and Shriver, C.
(2019), "Practical Applications of Macroeconomic Dashboards for Tactical Asset
Allocation", Practical Applications 6(4), 317. doi:10.3905/pa.6.4.317

Rules (meta.json "rules"):
1. Decide at each month-end using at most the last 700 sessions up to and
   including that day. Forward-fill missing values of the signal series.
2. Build four macro factors as daily series: (1) the 10-year yield, ^TNX;
   (2) the yield-curve slope, ^TNX minus ^IRX; (3) an inflation-expectations
   proxy, the ratio of the TIP adjusted close to the IEF adjusted close;
   (4) market stress, ^VIX.
3. Define five pairs as (first leg, second leg): (SPY, IEF), (IWD, IWF),
   (IWM, SPY), (EEM, EFA), (HYG, IEF).
4. For each factor, a session's level state is 'high' if the factor is above its
   median over the whole available window (up to 700 sessions ending on the
   decision date), otherwise 'low'.
5. A session's direction state is 'rising' if the factor is above its value 63
   sessions earlier, otherwise 'falling'. Sessions without a value 63 sessions
   earlier have no state.
6. For each pair, the forward one-year pair return at a past session s is the
   first leg's simple return from s to s+252 sessions minus the second leg's
   simple return over the same span. Use only sessions s for which s+252 is no
   later than the decision date.
7. For each pair and factor, take all such past sessions whose level and
   direction states both equal those on the decision date. If there are at least
   63 of them, the factor's vote is the sign (+1, -1 or 0) of their average
   forward pair return; otherwise the vote is 0.
8. A pair's score is the average of its four factor votes, between -1 and +1.
9. For each pair, add a weight of 0.20 times the score to the first leg and minus
   0.20 times the score to the second leg. Sum the weights of tickers that appear
   in several pairs (SPY, IEF). Gross exposure is therefore at most 2.
10. TIP, ^TNX, ^IRX and ^VIX are signals only and always have zero weight.
    Capital not used by the positions stays in cash. If fewer than 400 sessions
    of history are available, hold nothing.

Implementation notes
* "Sessions of history" are the rows of the window left after forward-filling the
  signal series and dropping leading rows where any series is still missing. The
  medians, the 63-session changes and the forward returns all use these rows.
* A factor equal to its median is 'low'; a change of exactly zero is 'falling'.
* The full weight vector is returned at every decision, with zeros where no
  position is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_SERIES = ["TIP", "^TNX", "^IRX", "^VIX"]
PAIRS = [
    ("SPY", "IEF"),
    ("IWD", "IWF"),
    ("IWM", "SPY"),
    ("EEM", "EFA"),
    ("HYG", "IEF"),
]
WINDOW = 700
MIN_HISTORY = 400
DIRECTION_SESSIONS = 63
FORWARD_SESSIONS = 252
MIN_MATCHES = 63
PAIR_WEIGHT = 0.20


class Strategy(BaseStrategy):
    universe = [
        "SPY", "IEF", "IWD", "IWF", "IWM", "EEM",
        "EFA", "HYG", "TIP", "^TNX", "^IRX", "^VIX",
    ]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        filled = prices.copy()
        filled[SIGNAL_SERIES] = filled[SIGNAL_SERIES].ffill()
        data = filled[self.universe].dropna()
        sessions = len(data)
        if sessions < MIN_HISTORY:
            return target

        factors = [
            data["^TNX"],
            data["^TNX"] - data["^IRX"],
            data["TIP"] / data["IEF"],
            data["^VIX"],
        ]

        # Past sessions with a direction state and a completed forward year.
        position = np.arange(sessions)
        eligible = (position >= DIRECTION_SESSIONS) & (
            position + FORWARD_SESSIONS <= sessions - 1
        )

        # For each factor, the past sessions in the same state as the decision date.
        matches = []
        for factor in factors:
            high = (factor > factor.median()).to_numpy()
            rising = (factor > factor.shift(DIRECTION_SESSIONS)).to_numpy()
            matches.append(eligible & (high == high[-1]) & (rising == rising[-1]))

        forward = data.shift(-FORWARD_SESSIONS) / data - 1.0

        for first, second in PAIRS:
            pair_return = (forward[first] - forward[second]).to_numpy()
            votes = []
            for match in matches:
                if int(match.sum()) >= MIN_MATCHES:
                    votes.append(float(np.sign(pair_return[match].mean())))
                else:
                    votes.append(0.0)
            score = sum(votes) / len(votes)
            target[first] += PAIR_WEIGHT * score
            target[second] -= PAIR_WEIGHT * score

        return target
