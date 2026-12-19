"""CHF-funded G10 carry with a volatility filter.

Paper: Hoffmann, A. (2012), "Determinants of carry trades in Central and
Eastern Europe", Applied Financial Economics. doi:10.1080/09603107.2012.663470
(The paper defines no trading rule; this is Backpapers' own construction
from its findings.)

Rules (meta.json "rules"):
1. Universe: USD, EUR, GBP, CAD, AUD, NZD, NOK, SEK and JPY, each held long
   against CHF as the funding currency. Use the pairs USD_CHF, EUR_CHF,
   GBP_CHF, CAD_CHF, AUD_CHF, NZD_CHF, CHF_NOK, CHF_SEK and CHF_JPY. Being
   long a currency against CHF means a positive weight in an xxx_CHF pair and
   a negative weight in a CHF_xxx pair.
2. At each month-end, compute each currency's annual interest rate minus the
   CHF rate, taking the sign from the pair's interest-rate difference (for a
   CHF_xxx pair, the foreign differential is the negative of the pair's
   base-minus-quote difference).
3. Select the 3 currencies with the highest differential, and only those
   whose differential is above 0.
4. Volatility filter: build an equal-weight basket of the daily returns of
   the 3 selected long-currency-vs-CHF positions (sign-adjusted for CHF_xxx
   pairs), using pair prices over the last 60 weekdays. Compute the basket's
   realised daily volatility over those 60 weekdays. Compute the same measure
   at each earlier date in the available history, up to about 500 weekdays.
   If the current value is above the 80th percentile of that history, hold no
   positions this month.
5. If the filter does not trigger, give each selected currency a weight of
   1/3 of NAV, long that currency against CHF (weight +1/3 in an xxx_CHF pair,
   -1/3 in a CHF_xxx pair). Gross exposure is at most 1. If fewer than 3
   currencies qualify, give each 1/3 and leave the rest in cash.
6. Hold until the next month-end.

Implementation notes
* Differential = ctx.carry[pair] for xxx_CHF pairs and -ctx.carry[pair] for
  CHF_xxx pairs. If ctx.carry lacks any pair, the strategy holds nothing.
  Ties in the ranking are broken by ticker name.
* The sign-adjusted daily return of a position is +simple return of an
  xxx_CHF pair and -simple return of a CHF_xxx pair (the return of the -1/3
  weight). The basket is the equal-weight mean over the selected currencies
  (fewer than 3 if fewer qualify).
* Realised volatility is the rolling 60-weekday sample standard deviation
  (ddof=1) of the basket's daily returns (not annualised; the percentile
  comparison does not depend on scaling). The current value is compared with
  the 80th percentile (linear interpolation) of the values at the earlier
  dates in the window (up to 500). Per the extraction notes, if fewer than 250
  earlier values exist the filter is not applied.
* Computed with plain numpy arrays (sliding windows) for speed.
* lookback = 561 weekdays: 560 daily returns give 501 rolling 60-day values,
  the current one plus 500 earlier ones.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "USD_CHF", "EUR_CHF", "GBP_CHF", "CAD_CHF", "AUD_CHF", "NZD_CHF",
    "CHF_NOK", "CHF_SEK", "CHF_JPY",
]
TOP_N = 3
WEIGHT = 1.0 / 3.0
VOL_WINDOW = 60
VOL_PERCENTILE = 80.0
MIN_HISTORY = 250


def _sign(pair: str) -> float:
    """+1 if long the foreign currency means long the pair, -1 for CHF_xxx."""
    return -1.0 if pair.startswith("CHF_") else 1.0


def _rolling_std(x: np.ndarray, window: int) -> np.ndarray:
    """Sample standard deviation over each full window of ``x``."""
    n = len(x)
    if n < window:
        return np.empty(0, dtype=float)
    idx = np.arange(window)[None, :] + np.arange(n - window + 1)[:, None]
    return np.std(x[idx], axis=1, ddof=1)


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 561

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {p: 0.0 for p in PAIRS}
        if any(p not in ctx.carry for p in PAIRS):
            return flat

        diffs = {p: _sign(p) * float(ctx.carry[p]) for p in PAIRS}
        qualified = [p for p in PAIRS if np.isfinite(diffs[p]) and diffs[p] > 0.0]
        ranked = sorted(qualified, key=lambda p: (-diffs[p], p))
        selected = ranked[:TOP_N]
        if not selected:
            return flat

        px = prices[selected].to_numpy(dtype=float)
        if px.shape[0] < 2:
            return flat
        signs = np.array([_sign(p) for p in selected], dtype=float)
        rets = (px[1:] / px[:-1] - 1.0) * signs
        basket = rets.mean(axis=1)
        vol = _rolling_std(basket, VOL_WINDOW)
        if len(vol) == 0:
            return flat
        current = float(vol[-1])
        history = vol[:-1]
        history = history[np.isfinite(history)]
        if len(history) >= MIN_HISTORY and np.isfinite(current):
            threshold = float(np.percentile(history, VOL_PERCENTILE))
            if current > threshold:
                return flat

        out = dict(flat)
        for p in selected:
            out[p] = float(_sign(p) * WEIGHT)
        return out
