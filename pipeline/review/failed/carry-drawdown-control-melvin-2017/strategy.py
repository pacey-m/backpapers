"""G10 currency carry with drawdown/stress control.

Paper: Melvin, M. T. and Shand, D. D. (2017), "When Carry Goes Bad: The
Magnitude, Causes, and Duration of Currency Carry Unwinds", Financial Analysts
Journal 73(1). doi:10.2469/faj.v73.n1.4

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed in instruments, covering EUR, GBP, AUD,
   NZD, JPY, CHF, CAD, NOK and SEK against USD.
2. At each month-end, get each pair's annual interest-rate difference (base
   minus quote). Convert it to each currency's rate relative to USD: for X_USD
   pairs use the difference as given; for USD_X pairs use its negative.
3. Rank the nine currencies by rate relative to USD. Go long the top 3 and
   short the bottom 3 currencies, each at 1/3 of NAV. In an X_USD pair, long
   currency X means a pair weight of +1/3 and short means -1/3. In a USD_X
   pair, long X means -1/3 and short X means +1/3. Base gross exposure is 2.0.
4. Stress overlay: build a synthetic carry return series by applying the new
   target weights to the pairs' daily returns over the last 260 sessions.
   Compute the cumulative level of that series.
5. Scale all weights by 0.5 if either condition holds: (a) the current level is
   more than 4% below its 120-session maximum; (b) the 20-session realized
   volatility of the synthetic series exceeds its 80th percentile over the
   last 260 sessions. Otherwise scale by 1.0.
6. The scaled weights are held until the next month-end. Gross exposure is
   therefore 2.0 normally and 1.0 under stress.

Implementation notes
* Rates come from ctx.carry at the decision date. If any pair's carry is
  missing or not finite, the strategy holds nothing (returns {}).
* Ties in the ranking are broken by pair name, so the result is deterministic.
* The synthetic series uses the 260 daily spot returns of the last 261 closes
  (price changes only; carry is not added, as the rules speak of pair returns).
  A non-finite daily return counts as 0. Its level is the cumulative product
  of (1 + return), starting from 1.
* (a) compares the last level with the maximum of the last 120 levels.
* (b) realized volatility is the sample standard deviation (ddof=1) of the
  last 20 synthetic returns; its 80th percentile (linear interpolation) is
  taken over the rolling 20-session volatility values available inside the
  260-session window (241 values).
* With fewer than 260 daily returns of history, the overlay is skipped
  (scale 1.0).
* The overlay is computed with plain numpy arrays to keep each call fast.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_LONG = 3
N_SHORT = 3
LEG_WEIGHT = 1.0 / 3.0
OVERLAY_WINDOW = 260
DD_WINDOW = 120
DD_TRIGGER = 0.04
VOL_WINDOW = 20
VOL_QUANTILE = 0.80
STRESS_SCALE = 0.5

UNIVERSE = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]


def _stress(prices: pd.DataFrame, target: dict[str, float]) -> bool:
    """True if the synthetic carry series is in a drawdown or high-vol regime."""
    px = prices[UNIVERSE].to_numpy(dtype=float)[-(OVERLAY_WINDOW + 1):]
    with np.errstate(divide="ignore", invalid="ignore"):
        rets = px[1:] / px[:-1] - 1.0
    rets = np.where(np.isfinite(rets), rets, 0.0)
    w = np.array([target[p] for p in UNIVERSE], dtype=float)
    synth = rets @ w

    level = np.cumprod(1.0 + synth)
    peak = float(np.max(level[-DD_WINDOW:]))
    in_drawdown = peak > 0.0 and float(level[-1]) / peak - 1.0 < -DD_TRIGGER

    n = len(synth)
    vols = np.array(
        [np.std(synth[i - VOL_WINDOW:i], ddof=1) for i in range(VOL_WINDOW, n + 1)],
        dtype=float,
    )
    high_vol = False
    if len(vols) > 0:
        high_vol = float(vols[-1]) > float(np.quantile(vols, VOL_QUANTILE))
    return bool(in_drawdown or high_vol)


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Currency rate relative to USD and the pair sign for "long the currency".
        rel_rate: dict[str, float] = {}
        sign: dict[str, float] = {}
        for pair in UNIVERSE:
            c = ctx.carry.get(pair)
            if c is None:
                return {}
            c = float(c)
            if not math.isfinite(c):
                return {}
            if pair.endswith("_USD"):
                rel_rate[pair] = c
                sign[pair] = 1.0
            else:
                rel_rate[pair] = -c
                sign[pair] = -1.0

        ranked = sorted(UNIVERSE, key=lambda p: (-rel_rate[p], p))
        target = {p: 0.0 for p in UNIVERSE}
        for p in ranked[:N_LONG]:
            target[p] = sign[p] * LEG_WEIGHT
        for p in ranked[-N_SHORT:]:
            target[p] = -sign[p] * LEG_WEIGHT

        scale = 1.0
        if len(prices) >= OVERLAY_WINDOW + 1 and _stress(prices, target):
            scale = STRESS_SCALE

        return {p: float(w * scale) for p, w in target.items()}
