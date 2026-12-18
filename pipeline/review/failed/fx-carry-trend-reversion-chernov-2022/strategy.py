"""G10 currency portfolio on carry, trend and mean-reversion signals.

Paper: Chernov, M., Dahlquist, M. and Lochstoer, L. A. (2022), "Pricing Currency
Risks", The Journal of Finance. doi:10.1111/jofi.13190

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed. For each pair define the currency's
   return versus USD: log change of the pair, sign-flipped for USD_xxx pairs so
   a positive value means the foreign currency strengthened.
2. At each month-end (last weekday session), compute for each currency three
   signals: (1) carry = the annual interest-rate difference of the currency
   versus USD, in the direction of a long position in the currency (positive
   when its rate exceeds the USD rate); (2) trend = cumulative return versus USD
   over the past 260 weekdays; (3) mean reversion = minus the cumulative return
   versus USD over the past 700 weekdays (as far as the history allows; use 650
   if 700 is not available).
3. Cross-sectionally standardise each signal across the nine currencies
   (subtract the mean, divide by the standard deviation). The combined score is
   the equal-weighted average of the three standardised signals.
4. Target position in each currency (long means long the foreign currency
   against USD, so for USD_xxx pairs the weight on the pair is the negative of
   the currency weight) = score divided by the sum of absolute scores, scaled so
   gross exposure across the nine pairs is 2.0 (sum of absolute weights = 2).
   Because scores are demeaned, the portfolio is roughly net-neutral across
   currencies, with USD absorbing the residual.
5. Hold until the next month-end, then recompute. No stops. Rebalance monthly.

Implementation notes
* Carry comes from ``ctx.carry[pair]`` = r(base) - r(quote): used as is for
  xxx_USD pairs and sign-flipped for USD_xxx pairs. If any pair is missing from
  ``ctx.carry`` (or any signal is NaN/inf), the strategy holds nothing.
* Cumulative return over N weekdays = log(P_t / P_{t-N}), sign-flipped for
  USD_xxx pairs. lookback = 701 rows gives the 700-weekday window; if fewer
  than 701 rows are passed, 650 weekdays are used (651 rows), and with fewer
  than that the mean-reversion signal is skipped and the score averages the
  remaining signals.
* Standardisation uses the population standard deviation (ddof=0). A signal
  with zero cross-sectional dispersion contributes zero.
* Weights are scaled to gross 2.0 times (1 - 1e-12), a negligible safety margin
  so floating-point rounding never exceeds the engine's 2.0 gross cap.
* If the sum of absolute scores is zero, no positions are held.
* Only the needed rows of ``prices`` are read and the arithmetic is done in
  numpy, to keep each call fast.
* The engine's forced first decision is not a month-end; the latest close is
  used as is.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TREND_DAYS = 260
REVERSION_DAYS = 700
REVERSION_FALLBACK = 650
GROSS = 2.0 * (1.0 - 1e-12)
UNIVERSE = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
SIGN = np.array([1.0 if t.endswith("_USD") else -1.0 for t in UNIVERSE])


def _standardise(signal: np.ndarray) -> np.ndarray:
    sd = float(np.std(signal))
    if not math.isfinite(sd) or sd <= 0.0:
        return np.zeros_like(signal)
    return (signal - float(np.mean(signal))) / sd


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = REVERSION_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in UNIVERSE}
        if any(t not in ctx.carry for t in UNIVERSE):
            return flat
        values = prices[UNIVERSE].to_numpy(dtype=float)
        n = values.shape[0]
        last = values[-1]

        def cum_return(days: int) -> np.ndarray:
            with np.errstate(all="ignore"):
                return np.log(last / values[-1 - days]) * SIGN

        carry = np.array([float(ctx.carry[t]) for t in UNIVERSE]) * SIGN
        signals = [carry]
        if n > TREND_DAYS:
            signals.append(cum_return(TREND_DAYS))
        if n > REVERSION_DAYS:
            signals.append(-cum_return(REVERSION_DAYS))
        elif n > REVERSION_FALLBACK:
            signals.append(-cum_return(REVERSION_FALLBACK))

        if any(not np.isfinite(s).all() for s in signals):
            return flat
        score = sum(_standardise(s) for s in signals) / len(signals)
        total = float(np.abs(score).sum())
        if not math.isfinite(total) or total <= 0.0:
            return flat
        pair_w = score / total * GROSS * SIGN
        return {t: float(pair_w[i]) for i, t in enumerate(UNIVERSE)}
