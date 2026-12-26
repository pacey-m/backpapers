"""Leveraged low-beta corporate bonds hedged with equities.

Paper: Koijen, R. S. J. and Yogo, M. (2023), "Understanding the Ownership
Structure of Corporate Bonds", American Economic Review: Insights.
doi:10.1257/aeri.20210550
(The trading rule is derived from the paper's low-beta, leveraged-holder
argument; the paper itself does not set out a trading rule.)

Rules (meta.json "rules"):
1. Decide at the last session of each month, using adjusted daily closes of LQD
   and SPY up to and including that day.
2. Volatility: for each ETF, take the standard deviation of daily log returns
   over the last 252 sessions.
3. Correlation: compute overlapping 3-session log returns (the sum of the last
   three daily log returns) for both ETFs, and take their correlation over all
   such observations available in the history window, using at most the most
   recent 700 sessions. Require at least 450 three-session observations;
   otherwise hold no position.
4. Beta of LQD to the equity market: beta = correlation x (volatility of LQD /
   volatility of SPY). Clip beta to the range 0 to 1. No shrinkage is applied.
5. Target weights: LQD = 2 / (1 + beta); SPY = -2 x beta / (1 + beta). Gross
   exposure is therefore 200% of NAV and the estimated equity beta of the
   portfolio is zero. If beta is clipped at 0, this is 200% LQD and no SPY
   position.
6. Hold these weights until the next month-end decision.

Implementation notes
* "At most the most recent 700 sessions" is read as the last 700 daily returns
  (lookback = 701 prices), which gives at most 698 three-session observations.
* Rows where either ETF has no return are dropped before the 3-session sums, so
  the two series stay aligned.
* If either volatility is zero or NaN, or the correlation is NaN, no position is
  held.
* The SPY weight is computed as LQD weight - 2, which equals
  -2 x beta / (1 + beta) and keeps gross exposure from exceeding 2 through
  floating-point rounding.
* The target weights are re-sent at every month-end, even if beta has barely
  changed. The engine's one forced initial decision is not a month-end; the same
  calculation is applied to the data available then.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252
CORR_WINDOW = 700
SUM_DAYS = 3
MIN_CORR_OBS = 450
GROSS = 2.0
BETA_MIN = 0.0
BETA_MAX = 1.0


class Strategy(BaseStrategy):
    universe = ["LQD", "SPY"]
    rebalance = "M"
    lookback = CORR_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"LQD": 0.0, "SPY": 0.0}

        returns = np.log(prices[["LQD", "SPY"]]).diff().dropna().iloc[-CORR_WINDOW:]
        summed = returns.rolling(SUM_DAYS).sum().dropna()
        if len(summed) < MIN_CORR_OBS:
            return flat

        vol = returns.iloc[-VOL_WINDOW:].std()
        vol_lqd = float(vol["LQD"])
        vol_spy = float(vol["SPY"])
        if not (vol_lqd > 0.0 and vol_spy > 0.0):
            return flat

        corr = float(summed["LQD"].corr(summed["SPY"]))
        beta = corr * vol_lqd / vol_spy
        if not np.isfinite(beta):
            return flat
        beta = min(max(beta, BETA_MIN), BETA_MAX)

        lqd = GROSS / (1.0 + beta)
        return {"LQD": lqd, "SPY": lqd - GROSS}
