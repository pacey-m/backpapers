"""G10 FX monthly trend (12-month sign rule).

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2019), "Long memory
and data frequency in financial markets", Journal of Statistical Computation
and Simulation. doi:10.1080/00949655.2019.1599377

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK, USD_SEK.
2. At the last session of each month, compute each pair's trailing 12-month
   return as the price at this month-end divided by the price at the month-end
   12 months earlier (about 260 weekdays) minus 1.
3. Signal: +1 if the return is positive, -1 if negative, 0 if exactly zero or
   history is insufficient.
4. Weight for each pair = signal / N, where N is the number of pairs with a
   valid signal, so the gross exposure is 1 (the sum of absolute weights).
5. Hold the weights until the next month-end. Remaining capital stays in cash.
   The strategy is long or short in all pairs at all times, with no flat periods.

Implementation notes
* Prices are the pair's own spot rate (QUOTE per BASE); a positive weight is
  long the base currency. Carry/rollover is handled by the engine and is not
  part of the signal.
* Month-end prices are the last row of each calendar month in the window; the
  decision date's close is the latest "month-end" row (on the engine's forced
  first decision, which is not a month-end, the latest close stands in for it).
  The month-end 12 months earlier is the 13th-from-last month-end row.
* "Valid signal" (the N in rule 4) is read as a non-zero signal: pairs with an
  exactly zero return, a missing price or insufficient history get weight 0
  and are not counted, so gross exposure is exactly 1 whenever any pair has a
  signal.
* lookback = 320 weekdays (about 14.7 months) always holds at least 13 month-ends.
* The month-end rows are found with plain numpy on the index (vectorised) to
  keep each call fast.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 12
GROSS = 1.0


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
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        n_rows = len(prices.index)
        if n_rows == 0:
            return flat

        idx = pd.DatetimeIndex(prices.index)
        ym = np.asarray(idx.year, dtype=np.int64) * 12 + np.asarray(idx.month, dtype=np.int64)
        is_last = np.ones(n_rows, dtype=bool)
        if n_rows > 1:
            is_last[:-1] = ym[1:] != ym[:-1]
        rows = np.flatnonzero(is_last)
        if len(rows) < MONTHS + 1:
            return flat

        vals = prices.to_numpy(dtype=float, copy=True)
        now = vals[rows[-1]]
        then = vals[rows[-(MONTHS + 1)]]
        cols = [str(c) for c in prices.columns]

        signals = dict(flat)
        for j, t in enumerate(cols):
            if t not in signals:
                continue
            p1, p0 = float(now[j]), float(then[j])
            if not (np.isfinite(p1) and np.isfinite(p0)) or p0 <= 0.0:
                continue
            ret = p1 / p0 - 1.0
            if ret > 0.0:
                signals[t] = 1.0
            elif ret < 0.0:
                signals[t] = -1.0

        n = sum(1 for s in signals.values() if s != 0.0)
        if n == 0:
            return flat
        return {t: float(GROSS * s / n) for t, s in signals.items()}
