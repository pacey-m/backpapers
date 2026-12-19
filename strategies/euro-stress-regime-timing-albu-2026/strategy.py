"""European stress regime and connectedness timing.

Paper: Albu, L.-L., Lupu, I. and Lupu, R. (2026), "Volatility Regime Shifts and
Stress Transmission in European Capital Markets: A Dynamic Connectedness
Approach", Journal of Financial Studies. doi:10.55654/jfs.2026.11.21.02

Rules (meta.json "rules"):
1. Universe: EWG, EWQ, EWN, EWU, EWL, EWP, EWI. Decide on the last session of
   each week.
2. Compute daily returns for each ETF. Build the equal-weight basket return as
   the mean of the seven daily returns.
3. Volatility regime: compute the 21-session standard deviation of basket
   returns at each date over the available history (up to about 700 sessions).
   The current value is in the high regime if its percentile rank within the
   last 500 sessions of this series is at least 0.67.
4. Connectedness proxy: the average pairwise correlation of the seven ETFs'
   daily returns over the last 63 sessions. Elevated if it exceeds the median
   of this rolling 63-session average correlation computed at each date over
   the last 500 sessions.
5. Stress = high volatility regime AND elevated connectedness.
6. If stress is false, hold 1/7 (about 14.3%) in each ETF, long, for a total of
   100%. If stress is true, hold all cash (all weights 0).
7. Cash earns nothing. The strategy is expected to be in cash roughly 20-30% of
   the time.
8. If fewer than 300 sessions of history are available, hold the equal-weight
   basket.

Implementation notes
* Percentile rank = fraction of the last 500 values of the rolling volatility
  series (current value included) that are <= the current value.
* The median reference for the correlation series is taken over its last 500
  values, current value included. If either series has fewer than 500 values,
  whatever is available is used (subject to the 300-session minimum, rule 8).
* Rolling standard deviation uses pandas' default sample estimator (ddof=1).
* The average pairwise correlation is the mean of the 21 rolling 63-session
  pairwise correlations.
* Tickers without a valid latest price are dropped and the basket is
  re-normalised over the rest (the engine normally guarantees prices).
* The weights are re-sent every week, so the basket is rebalanced to equal
  weight weekly while not in stress.
* lookback = 700 sessions.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 21
CORR_WINDOW = 63
REF_WINDOW = 500
HIGH_PCT = 0.67
MIN_HISTORY = 300


class Strategy(BaseStrategy):
    universe = ["EWG", "EWQ", "EWN", "EWU", "EWL", "EWP", "EWI"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        valid = [t for t in self.universe
                 if t in prices.columns and math.isfinite(float(last[t])) and float(last[t]) > 0.0]
        if not valid:
            return {}
        basket = {t: 1.0 / len(valid) for t in valid}

        if len(prices) < MIN_HISTORY:
            return basket

        rets = prices[valid].pct_change(fill_method=None).iloc[1:]

        # Volatility regime
        basket_ret = rets.mean(axis=1, skipna=True)
        vol = basket_ret.rolling(VOL_WINDOW).std().dropna().iloc[-REF_WINDOW:]
        if vol.empty:
            return basket
        vol_now = float(vol.iloc[-1])
        pct_rank = float((vol.to_numpy() <= vol_now).mean())
        high_vol = pct_rank >= HIGH_PCT

        # Connectedness proxy
        pair_corrs = []
        for i, a in enumerate(valid):
            for b in valid[i + 1:]:
                pair_corrs.append(rets[a].rolling(CORR_WINDOW).corr(rets[b]))
        if not pair_corrs:
            return basket
        avg_corr = pd.concat(pair_corrs, axis=1).mean(axis=1, skipna=True)
        avg_corr = avg_corr.replace([np.inf, -np.inf], np.nan).dropna().iloc[-REF_WINDOW:]
        if avg_corr.empty:
            return basket
        elevated = float(avg_corr.iloc[-1]) > float(avg_corr.median())

        if high_vol and elevated:
            return {t: 0.0 for t in self.universe}
        return basket
