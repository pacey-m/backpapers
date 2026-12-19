"""Good carry: volatility-adjusted G10 carry excluding AUD and JPY.

Paper: Bekaert, G. and Panayotov, G. (2018), "Good Carry, Bad Carry",
Journal of Financial and Quantitative Analysis. doi:10.1017/s0022109019000887

Rules (meta.json "rules"):
1. Universe: the 28 pairs formed from USD, EUR, GBP, CHF, CAD, NZD, NOK and SEK.
   AUD and JPY are never traded.
2. At each month-end, for each pair read the annual interest-rate difference
   (base minus quote) on the decision date.
3. Compute each pair's realised volatility as the standard deviation of daily
   log returns over the last 60 weekdays, annualised.
4. Score = absolute rate difference divided by volatility. The direction is long
   the pair if the base rate is higher than the quote rate, short the pair
   otherwise.
5. Select the 3 pairs with the highest score, skipping any pair whose rate
   difference is below 0.25% in absolute value.
6. Give each selected pair weight 1/3 in its direction. All other pairs get 0.
   Unfilled slots stay in cash.
7. Rebalance monthly. Gross exposure is at most 1.

Implementation notes
* The rate difference is ctx.carry[pair] = r(base) - r(quote), a yearly fraction.
  A pair missing from ctx.carry is skipped.
* Volatility: sample standard deviation (ddof=1) of the last 60 daily log
  returns (61 prices), annualised with sqrt(260) (forex runs on the weekday
  calendar). Pairs without 60 finite returns or with zero volatility are skipped.
* Computed with plain numpy arrays for speed.
* Ties in score are broken by ticker name so the output is deterministic.
* If fewer than 3 pairs qualify, the qualifying pairs still get 1/3 each and the
  rest stays in cash.
* The engine's one forced initial decision is not a month-end; the rule is
  applied there with the data of that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
ANNUALISATION = 260
TOP_N = 3
MIN_ABS_CARRY = 0.0025
SLOT_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "NZD_USD", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
        "EUR_GBP", "EUR_CHF", "EUR_CAD", "EUR_NZD", "EUR_NOK", "EUR_SEK",
        "GBP_CHF", "GBP_CAD", "GBP_NZD", "GBP_NOK", "GBP_SEK",
        "CAD_CHF", "NZD_CHF", "CHF_NOK", "CHF_SEK", "NZD_CAD", "NOK_SEK",
        "NZD_NOK", "NZD_SEK", "CAD_NOK", "CAD_SEK",
    ]
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        carry_map = dict(ctx.carry)
        cols = [c for c in self.universe if c in prices.columns]
        if len(cols) == 0 or len(prices) < VOL_WINDOW + 1:
            return out

        arr = prices[cols].to_numpy(dtype=float, copy=True)[-(VOL_WINDOW + 1):]
        with np.errstate(divide="ignore", invalid="ignore"):
            rets = np.diff(np.log(arr), axis=0)
        valid = np.isfinite(rets).all(axis=0)
        safe = np.where(np.isfinite(rets), rets, 0.0)
        vols = safe.std(axis=0, ddof=1) * math.sqrt(ANNUALISATION)

        candidates: list[tuple[float, str, float]] = []
        for i, pair in enumerate(cols):
            carry = carry_map.get(pair)
            if carry is None:
                continue
            carry = float(carry)
            if not math.isfinite(carry) or abs(carry) < MIN_ABS_CARRY:
                continue
            if not valid[i]:
                continue
            vol = float(vols[i])
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            direction = 1.0 if carry > 0 else -1.0
            candidates.append((abs(carry) / vol, pair, direction))

        candidates.sort(key=lambda c: (-c[0], c[1]))
        for _, pair, direction in candidates[:TOP_N]:
            out[pair] = float(direction * SLOT_WEIGHT)
        return out
