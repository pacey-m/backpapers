"""G10 currency portfolio on carry, trend and mean-reversion signals.

Paper: Chernov, M., Dahlquist, M. and Lochstoer, L. A. (2022), "Pricing
Currency Risks", The Journal of Finance. doi:10.1111/jofi.13190
(This is a simplified, rule-based proxy, not the paper's mean-variance optimiser.)

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed in instruments. A long position in a
   pair is long its base currency against its quote currency.
2. Decide on the last weekday of each month, using the data available on that date.
3. Signal 1, carry: for each pair, take the annual interest-rate difference
   (base minus quote) read on the decision date.
4. Signal 2, trend: for each pair, take the log price return over the last
   260 weekdays, skipping nothing.
5. Signal 3, mean reversion: for each pair, take minus the log price return
   over the last 600 weekdays. Skip the signal (treat it as 0) if fewer than
   600 observations are available.
6. Standardise each signal cross-sectionally on the decision date: subtract
   the mean across the nine pairs and divide by the standard deviation. Set
   the standardised value to 0 if the standard deviation is 0.
7. Combined score = equal-weighted average of the three standardised signals.
8. Estimate each pair's volatility as the standard deviation of daily log
   returns over the last 60 weekdays. The raw weight is score divided by volatility.
9. Scale the raw weights so that the sum of absolute weights is 1.5 (a
   net-dollar-neutral construction is not enforced). Hold the weights until
   the next month-end.
10. Positions earn or pay the rollover automatically. Cash is not used.

Implementation notes
* Forex runs on the 24/5 calendar, so rebalance "M" decides on the last
  weekday of each month. (The engine's forced first decision is not a
  month-end; it is treated like any other decision.)
* Carry is ctx.carry[pair] = r(base) - r(quote). If any pair's carry is
  missing, the strategy holds nothing that month.
* An N-weekday log return is ln(P_t / P_{t-N}), which needs N+1 rows. The
  600-weekday mean-reversion signal is 0 for every pair if fewer than 601
  rows are available, or for a single pair whose price N rows back is
  missing. lookback = 620 leaves room for it.
* The cross-sectional standard deviation uses the sample definition
  (ddof=1); since every signal is scaled by the same factor and the weights
  are then rescaled to gross 1.5, the choice does not affect the result.
* A pair with a zero or undefined volatility gets weight 0. If all raw
  weights are 0, no position is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TREND_DAYS = 260
REVERSION_DAYS = 600
VOL_DAYS = 60
GROSS = 1.5


def _standardise(signal: pd.Series) -> pd.Series:
    sd = float(signal.std())
    if not np.isfinite(sd) or sd == 0.0:
        return pd.Series(0.0, index=signal.index)
    return (signal - signal.mean()) / sd


def _log_return(prices: pd.DataFrame, days: int) -> pd.Series:
    if len(prices) < days + 1:
        return pd.Series(0.0, index=prices.columns)
    ret = np.log(prices.iloc[-1] / prices.iloc[-(days + 1)])
    return ret.replace([np.inf, -np.inf], np.nan).fillna(0.0)


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 620

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        pairs = list(self.universe)
        if any(p not in ctx.carry for p in pairs):
            return {}
        px = prices[pairs]

        carry = pd.Series({p: float(ctx.carry[p]) for p in pairs})
        trend = _log_return(px, TREND_DAYS)
        reversion = -_log_return(px, REVERSION_DAYS)

        score = (_standardise(carry) + _standardise(trend) + _standardise(reversion)) / 3.0

        daily = np.log(px / px.shift(1)).iloc[-VOL_DAYS:]
        vol = daily.std()

        raw = {}
        for p in pairs:
            v = float(vol[p])
            s = float(score[p])
            if np.isfinite(v) and v > 0.0 and np.isfinite(s):
                raw[p] = s / v
            else:
                raw[p] = 0.0

        total = sum(abs(w) for w in raw.values())
        if total <= 0.0 or not np.isfinite(total):
            return {}
        return {p: float(GROSS * w / total) for p, w in raw.items()}
