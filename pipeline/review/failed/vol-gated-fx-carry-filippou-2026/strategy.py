"""G10 FX carry switched off in high global FX volatility.

Paper: Filippou, I., Rapach, D. E., Taylor, M. and Zhou, G. (2026), "Economic
Fundamentals and Short-Run Exchange Rate Prediction: A Machine-Learning
Perspective", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103391

Rules (meta.json "rules"):
1. Universe: nine USD pairs. For each pair, read the annual interest-rate
   difference on the decision date. Convert it to each foreign currency's yield
   minus the US yield: for pairs quoted XXX_USD this is the pair's difference;
   for pairs quoted USD_XXX it is the negative of the pair's difference.
2. Rebalance on the last weekday session of each month.
3. Global FX volatility (GVOL): on each weekday compute the cross-sectional mean
   of the absolute daily log price changes of the nine pairs. Take its average
   over the last 21 weekdays as the current GVOL.
4. Gate: compute the 75th percentile of the daily series of this 21-day average
   GVOL over the previous 520 weekdays, using only data up to the decision date,
   with at least 260 weekdays of history required. If current GVOL is above that
   percentile, hold all-cash (all weights 0) for the next month.
5. Otherwise, rank the nine foreign currencies by yield differential versus the
   USD. Go long the top three currencies and short the bottom three, each leg
   with weight 1/6 of NAV, giving gross exposure of 1.0.
6. Implement a long position in a currency as long XXX_USD or short USD_XXX; a
   short position in a currency is the reverse. The middle three currencies get 0.
7. Weights are held until the next month-end decision.

Implementation notes
* "The previous 520 weekdays" is read as the last 520 values of the daily
  21-day-average GVOL series, ending at and including the decision date
  (linear-interpolation percentile). If fewer than 260 values exist, the
  strategy holds cash (as the extraction notes say).
* The GVOL computation is vectorised in plain numpy (cumulative sums for the
  rolling mean) to keep each call fast; missing prices are skipped in the
  cross-sectional mean, and a 21-day window containing a missing day is dropped.
* If ctx.carry lacks any of the nine pairs, the strategy holds cash.
* Ties in the yield ranking are broken alphabetically by currency code.
* lookback = 545 weekdays: 21 + 520 rows are needed for a full 520-value window.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# pair -> (foreign currency, sign converting pair carry to foreign-minus-US yield)
PAIRS = {
    "EUR_USD": ("EUR", 1.0),
    "GBP_USD": ("GBP", 1.0),
    "AUD_USD": ("AUD", 1.0),
    "NZD_USD": ("NZD", 1.0),
    "USD_JPY": ("JPY", -1.0),
    "USD_CHF": ("CHF", -1.0),
    "USD_CAD": ("CAD", -1.0),
    "USD_NOK": ("NOK", -1.0),
    "USD_SEK": ("SEK", -1.0),
}
PAIR_LIST = list(PAIRS)
VOL_WINDOW = 21
PCT_WINDOW = 520
MIN_HISTORY = 260
GATE_PERCENTILE = 75.0
N_LEG = 3
LEG_WEIGHT = 1.0 / 6.0


def _gvol_series(prices: pd.DataFrame) -> np.ndarray:
    """Finite values of the 21-weekday average of the daily cross-sectional GVOL."""
    arr = prices[PAIR_LIST].to_numpy(dtype=float)
    arr = np.where(arr > 0.0, arr, np.nan)
    moves = np.abs(np.diff(np.log(arr), axis=0))
    valid = np.isfinite(moves)
    count = valid.sum(axis=1)
    total = np.where(valid, moves, 0.0).sum(axis=1)
    daily = np.where(count > 0, total / np.maximum(count, 1), np.nan)
    if len(daily) < VOL_WINDOW:
        return np.empty(0)
    fin = np.isfinite(daily)
    csum = np.concatenate(([0.0], np.cumsum(np.where(fin, daily, 0.0))))
    ccnt = np.concatenate(([0], np.cumsum(fin.astype(np.int64))))
    win_sum = csum[VOL_WINDOW:] - csum[:-VOL_WINDOW]
    win_cnt = ccnt[VOL_WINDOW:] - ccnt[:-VOL_WINDOW]
    rolling = np.where(win_cnt == VOL_WINDOW, win_sum / VOL_WINDOW, np.nan)
    return rolling[np.isfinite(rolling)]


class Strategy(BaseStrategy):
    universe = PAIR_LIST
    rebalance = "M"
    lookback = 545

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {p: 0.0 for p in PAIR_LIST}

        # Global FX volatility gate
        gvol = _gvol_series(prices)[-PCT_WINDOW:]
        if len(gvol) < MIN_HISTORY:
            return flat
        current = float(gvol[-1])
        threshold = float(np.percentile(gvol, GATE_PERCENTILE))
        if not math.isfinite(current) or not math.isfinite(threshold) or current > threshold:
            return flat

        # Carry ranking of foreign currencies versus USD
        yields = []
        for pair in PAIR_LIST:
            ccy, sign = PAIRS[pair]
            rate = ctx.carry.get(pair)
            if rate is None or not math.isfinite(float(rate)):
                return flat
            yields.append((sign * float(rate), ccy, pair))
        ranked = sorted(yields, key=lambda x: (-x[0], x[1]))

        out = dict(flat)
        for _, _, pair in ranked[:N_LEG]:
            out[pair] = PAIRS[pair][1] * LEG_WEIGHT
        for _, _, pair in ranked[-N_LEG:]:
            out[pair] = -PAIRS[pair][1] * LEG_WEIGHT
        return {p: float(w) for p, w in out.items()}
