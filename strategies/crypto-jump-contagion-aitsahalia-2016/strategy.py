"""Crypto jump contagion timing.

Paper: Aït-Sahalia, Y. and Hurd, T. R. (2016), "Portfolio Choice in Markets with
Contagion", Journal of Financial Econometrics. doi:10.1093/jjfinec/nbv024

Rules (meta.json "rules"):
1. Each calendar day, compute the daily log return of each of the three coins
   from daily closes.
2. A coin has a down jump on day t (J = 1, otherwise 0) if its log return on day
   t is below -2 times the sample standard deviation of its previous 60 daily
   log returns (days t-60 to t-1, day t excluded).
3. For each coin i, compute an excitation score E_i as the sum over lags k = 0 to
   89 days (k = 0 is the decision day) of 2^(-k/10) x (J_i(t-k) + 0.5 x the sum
   of J_j(t-k) over the other two coins). A jump therefore loses half its effect
   every 10 days, and a jump in another coin counts half as much as the coin's
   own.
4. If fewer than 90 days of jump indicators are available, use those available.
   A coin with fewer than 30 days of jump indicators gets weight 0, and its
   missing jump indicators count as 0 in the other coins' scores.
5. Set each coin's position score s_i = 1 - E_i / 1.5, limited to the range -1
   to +1. It is fully long with no recent jumps, flat at E_i = 1.5 and fully
   short at E_i of 3 or more.
6. The target weight of each coin is s_i / 3, so gross exposure is at most 100%
   of NAV. The rest stays in cash.
7. Rebalance to the target weights every day. In calm periods the portfolio is
   close to fully long. We expect it to be materially below full exposure much
   of the time and net short during clustered sell-offs.

Implementation notes
* Returns are computed per coin on its own non-missing closes. A coin's first
  jump indicator needs 60 earlier returns plus the day's own return (62 closes
  including day t). Days without an indicator count as 0 in every score.
* If the 60-day standard deviation is zero or NaN, J = 0.
* The 90 lags are the last 90 calendar days (rows) of the price window.
* A coin's weight is always s_i / 3, even when another coin is not yet eligible.
* lookback = 151 days: 90 jump indicators, the oldest of which needs 60 earlier
  returns (61 closes). Because ETH-USD starts on 2017-11-09, the engine's
  late-start rule begins the backtest once 151 ETH closes exist.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
JUMP_SD = 2.0
SCORE_WINDOW = 90
HALF_LIFE = 10.0
CROSS_WEIGHT = 0.5
MIN_INDICATORS = 30
FLAT_SCORE = 1.5
SLOTS = 3


def _jump_indicators(close: pd.Series) -> pd.Series:
    """Down-jump indicators (0 or 1) for the days that have 60 earlier returns."""
    own = close.dropna()
    returns = np.log(own / own.shift(1))
    previous_sd = returns.rolling(VOL_WINDOW).std().shift(1)
    jumps = (returns < -JUMP_SD * previous_sd) & (previous_sd > 0.0)
    return jumps.astype(float).iloc[VOL_WINDOW + 1:]


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "D"
    lookback = 151

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        days = prices.index[-SCORE_WINDOW:]
        indicators = pd.DataFrame(
            {coin: _jump_indicators(prices[coin]).reindex(days) for coin in self.universe},
            index=days,
        )
        available = indicators.notna().sum()

        lags = np.arange(len(days) - 1, -1, -1)
        decay = 2.0 ** (-lags / HALF_LIFE)
        decayed = indicators.fillna(0.0).mul(decay, axis=0).sum()
        total = float(decayed.sum())

        target: dict[str, float] = {}
        for coin in self.universe:
            if available[coin] < MIN_INDICATORS:
                target[coin] = 0.0
                continue
            own = float(decayed[coin])
            excitation = own + CROSS_WEIGHT * (total - own)
            score = min(max(1.0 - excitation / FLAT_SCORE, -1.0), 1.0)
            target[coin] = score / SLOTS
        return target
