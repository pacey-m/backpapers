"""Rolling autocorrelation regime rule on G10 currency pairs.

Paper: Lim, K.-P. and Brooks, R. (2011), "The Evolution of Stock Market
Efficiency over Time: A Survey of the Empirical Literature", Journal of
Economic Surveys 25(1), 69-108. doi:10.1111/j.1467-6419.2009.00611.x
(The survey specifies no trading rule; this rule is the library's own construction.)

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK, USD_SEK. Decide each weekday (rebalance D).
2. For each pair, take the last 251 daily closes and compute 250 daily log
   returns r_t.
3. Compute rho as the Pearson correlation between r_t and r_{t-1} over those
   250 returns (lag-1 autocorrelation).
4. Let s be the sign of the most recent daily log return (0 if exactly zero).
5. If rho > 0.05, the pair's position direction is s (momentum). If
   rho < -0.05, the direction is -s (reversal). Otherwise the direction is 0.
6. Each pair's target weight is direction / 9, so gross exposure is at most 1.
   Pairs with direction 0 get weight 0 and the rest stays in cash.
7. Weights are recomputed every day, and the engine executes at the next
   session's close.

Implementation notes
* The window includes the decision date's close and return. The 250 returns
  give 249 (r_t, r_{t-1}) pairs; rho is their Pearson correlation
  (pandas Series.autocorr(lag=1)), the simplest reading of rule 3.
* A pair with fewer than 251 valid, positive closes in the window, or whose rho
  is NaN (e.g. constant returns), gets direction 0.
* Prices are spot rates (ECB reference rates); carry is earned or paid by the
  engine but plays no part in the signal, as the rules do not mention it.
* Full target weights are returned every day, as rule 7 says; unchanged weights
  cost only the drift rebalancing the engine charges.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_CLOSES = 251
THRESHOLD = 0.05
N_PAIRS = 9


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "D"
    lookback = N_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = 0.0
            if t not in prices.columns:
                continue
            closes = prices[t].iloc[-N_CLOSES:]
            if len(closes) < N_CLOSES or closes.isna().any() or (closes <= 0).any():
                continue
            rets = np.log(closes).diff().iloc[1:]
            rho = rets.autocorr(lag=1)
            if rho is None or not np.isfinite(rho):
                continue
            s = float(np.sign(rets.iloc[-1]))
            if rho > THRESHOLD:
                direction = s
            elif rho < -THRESHOLD:
                direction = -s
            else:
                direction = 0.0
            out[t] = float(direction / N_PAIRS)
        return out
