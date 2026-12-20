"""Bull-regime probability trend filter on BTC and ETH.

Paper: Dai, M., Zhang, Q. and Zhu, Q. J. (2010), "Trend Following Trading under
a Regime Switching Model", SIAM Journal on Financial Mathematics 1(1), 780-810.
doi:10.1137/090770552

Rules (meta.json "rules"):
1. Each day, for each of BTC-USD and ETH-USD, take the last up to 700 daily
   closes up to the decision date and compute daily log returns r_t.
2. Two-state hidden Markov filter with fixed parameters (365-day
   annualisation): bull daily drift mu_b = +1.0/365, bear daily drift
   mu_r = -1.0/365 (log-return drift of +100% and -100% per year).
3. Daily volatility sigma_t is the sample standard deviation of the last 60
   daily log returns up to t (use all available returns if fewer than 60
   exist, but at least 20). Returns in the first 20 days of the window are used
   only to start the volatility estimate, so the filter starts at the 21st
   return.
4. Daily switching probabilities: bull to bear = 1/180, bear to bull = 1/90.
5. Start with bull probability p = 0.5 and the position flat. For each t:
   prior q = p*(1 - 1/180) + (1 - p)*(1/90);
   likelihoods L_b = exp(-(r_t - mu_b)^2/(2 sigma_t^2)),
   L_r = exp(-(r_t - mu_r)^2/(2 sigma_t^2));
   posterior p = q*L_b / (q*L_b + (1 - q)*L_r). The common
   1/(sigma*sqrt(2*pi)) factor cancels.
6. Hysteresis, replayed through the window from flat: if flat and p > 0.7,
   become long; if long and p < 0.3, become flat. Otherwise keep the state.
   The position on the decision date is the replayed end state.
7. Weights: each coin held long gets 0.5 of NAV and a coin in cash gets 0, so
   gross exposure is at most 1. No shorts, no leverage, and idle cash earns
   nothing.
8. Expected to be out of the market (cash) in roughly 40-50% of days per coin,
   mostly in prolonged bear phases.

Implementation notes
* The filter is recomputed from scratch on every call over the window passed
  in (lookback = 700 days), so the output depends only on the input.
* sigma_t includes r_t itself ("up to t"): a rolling 60-return sample standard
  deviation (ddof=1) with a minimum of 20 returns. The filter runs from the 21st
  return (zero-based index 20) onward.
* The posterior is computed in the algebraically identical form
  p = 1 / (1 + (1-q)/q * exp(-d)), d = ((r-mu_r)^2 - (r-mu_b)^2) / (2 sigma^2),
  which avoids underflow when both likelihoods are tiny. If sigma_t is zero or
  NaN, p is left unchanged for that day.
* NaN closes are dropped per coin; a coin with fewer than 21 returns gets 0.
* The full target weights are returned every day.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MU_BULL = 1.0 / 365.0
MU_BEAR = -1.0 / 365.0
P_BULL_TO_BEAR = 1.0 / 180.0
P_BEAR_TO_BULL = 1.0 / 90.0
VOL_WINDOW = 60
VOL_MIN = 20
P_START = 0.5
BUY_THRESHOLD = 0.7
SELL_THRESHOLD = 0.3
COIN_WEIGHT = 0.5
MAX_EXP = 700.0


def _replayed_long(closes: pd.Series) -> bool:
    """Replay the regime filter and hysteresis through the window; True if long at the end."""
    closes = closes.dropna()
    closes = closes[closes > 0]
    rets = np.log(closes).diff().dropna()
    if len(rets) < VOL_MIN + 1:
        return False
    sigma = rets.rolling(VOL_WINDOW, min_periods=VOL_MIN).std().to_numpy()
    r = rets.to_numpy()

    p = P_START
    long = False
    for t in range(VOL_MIN, len(r)):
        q = p * (1.0 - P_BULL_TO_BEAR) + (1.0 - p) * P_BEAR_TO_BULL
        s = sigma[t]
        if np.isfinite(s) and s > 0.0 and np.isfinite(r[t]):
            d = ((r[t] - MU_BEAR) ** 2 - (r[t] - MU_BULL) ** 2) / (2.0 * s * s)
            d = max(min(d, MAX_EXP), -MAX_EXP)
            p = 1.0 / (1.0 + (1.0 - q) / q * math.exp(-d))
        if not long and p > BUY_THRESHOLD:
            long = True
        elif long and p < SELL_THRESHOLD:
            long = False
    return long


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            held = t in prices.columns and _replayed_long(prices[t])
            out[t] = COIN_WEIGHT if held else 0.0
        return out
