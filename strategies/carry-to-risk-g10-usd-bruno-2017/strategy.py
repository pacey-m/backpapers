"""G10 carry-to-risk currency spread (dollar carry favourability).

Paper: Bruno, V. G. and Shin, H. S. (2017), "Global Dollar Credit and Carry
Trades: A Firm-Level Analysis", Review of Financial Studies.
doi:10.1093/rfs/hhw099

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed in instruments, held equally weighted
   within the long and short legs.
2. At each month-end session, for each pair compute the annual interest-rate
   difference as provided by the engine (positive means long the pair earns
   carry).
3. Compute each pair's realised volatility as the standard deviation of its
   daily log returns over the last 60 sessions, annualised with sqrt(260).
4. Carry-to-risk = interest-rate difference divided by realised volatility.
5. Rank the nine pairs by carry-to-risk. Go long the top 3 pairs with weight
   +0.25 each, and short the bottom 3 pairs with weight -0.25 each (gross 1.5).
   Leave the middle 3 at zero.
6. Rebalance monthly. The carry-to-risk ranking is cross-sectional, so the
   portfolio is always about market neutral and is not expected to be flat.

Implementation notes
* The interest-rate difference is ``ctx.carry[pair]`` = r(base) - r(quote), so a
  positive value means a long position in the pair earns carry, as the rules ask.
* Volatility uses the sample standard deviation (ddof=1) of the last 60 daily
  log returns (61 closes); lookback = 70 sessions covers it.
* A pair is excluded if its carry is missing or not finite, or if its
  volatility is zero, NaN or computed from fewer than 60 returns (extraction
  notes).
* If fewer than 6 pairs are valid the decision is skipped. Ambiguity: we read
  "skip" as holding nothing (return {}), in line with the engine's guidance to
  hold nothing when ``ctx.carry`` lacks a pair the rules need.
* Ties in carry-to-risk are broken deterministically by ticker name.
* The engine's forced first decision is not a month-end; the same rule is
  applied there on the latest 60 sessions.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
ANNUALISATION = 260
N_LEG = 3
LEG_WEIGHT = 0.25
MIN_VALID = 6


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        log_ret = np.log(prices[self.universe]).diff().iloc[-VOL_WINDOW:]
        vol = log_ret.std() * math.sqrt(ANNUALISATION)
        counts = log_ret.count()

        scores: list[tuple[float, str]] = []
        for t in self.universe:
            carry = ctx.carry.get(t)
            v = float(vol[t])
            if carry is None or not math.isfinite(float(carry)):
                continue
            if counts[t] < VOL_WINDOW or not math.isfinite(v) or v <= 0.0:
                continue
            scores.append((float(carry) / v, t))

        if len(scores) < MIN_VALID:
            return {}

        ranked = sorted(scores, key=lambda s: (-s[0], s[1]))
        out = {t: 0.0 for t in self.universe}
        for _, t in ranked[:N_LEG]:
            out[t] = LEG_WEIGHT
        for _, t in ranked[-N_LEG:]:
            out[t] = -LEG_WEIGHT
        return out
