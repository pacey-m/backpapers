"""Forecasting currencies from stock return differentials (uncovered equity parity).

Paper: Salisu, A. A., Cuñado, J., Isah, K. O. and Gupta, R. (2021), "Stock markets
and exchange rate behavior of the BRICS", Journal of Forecasting.
doi:10.1002/for.2795

Rules (meta.json "rules"):
1. Traded currencies and their local stock index: FXE with ^FCHI, FXY with ^N225,
   FXB with ^FTSE, FXA with ^AXJO, FXC with ^GSPTSE, FXF with ^SSMI. The US market
   is ^GSPC and the oil series is USO. Indices and USO are signals only and always
   have zero weight.
2. Decide at the last session of each week. Forward-fill missing daily values, then
   take each series' close on the last session of every week and compute simple
   weekly returns.
3. For each currency, define in week s: x1(s) = local index weekly return minus
   ^GSPC weekly return; x2(s) = USO weekly return; y(s) = currency ETF weekly
   return (positive means the foreign currency rose against the dollar).
4. For each currency, estimate by ordinary least squares
   y(s+1) = a + b*x1(s) + c*x2(s), using the 104 most recent pairs whose y(s+1) is
   already known at the decision date t (s from t-104 to t-1). If fewer than 104
   complete pairs exist, the weight for that currency is 0.
5. Forecast next week's currency return as a + b*x1(t) + c*x2(t).
6. If the forecast is positive, set the currency ETF's weight to +1/6; if
   negative, -1/6; if exactly zero or unavailable, 0. Gross exposure is therefore
   at most 1.
7. Hold the weights until the next weekly decision. Uninvested capital stays in
   cash.

Implementation notes
* Weeks are calendar weeks ending on Friday. The decision date's close is week t.
  (The engine's one forced initial decision may fall mid-week; there the latest
  close stands in for the week's close.)
* The estimation pairs are exactly s = t-104 to t-1. If any of them has a missing
  value, fewer than 104 complete pairs exist in that span and the weight is 0
  (older pairs are not used to fill the gap).
* 104 pairs plus week t need 105 weekly returns, hence 106 weekly closes.
  lookback = 540 sessions covers this with a margin.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOCAL_INDEX = {
    "FXE": "^FCHI",
    "FXY": "^N225",
    "FXB": "^FTSE",
    "FXA": "^AXJO",
    "FXC": "^GSPTSE",
    "FXF": "^SSMI",
}
US_INDEX = "^GSPC"
OIL = "USO"
PAIRS = 104
SLICE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = [
        "FXE", "FXY", "FXB", "FXA", "FXC", "FXF",
        "^FCHI", "^N225", "^FTSE", "^AXJO", "^GSPTSE", "^SSMI", "^GSPC", "USO",
    ]
    rebalance = "W"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices.ffill()
        weekly = filled.groupby(filled.index.to_period("W-FRI")).last()
        returns = weekly.pct_change().iloc[1:]

        target = {etf: 0.0 for etf in LOCAL_INDEX}
        if len(returns) < PAIRS + 1:
            return target

        # The last PAIRS + 1 weeks: s = t-104 ... t.
        recent = returns.iloc[-(PAIRS + 1):]
        oil = recent[OIL].to_numpy(dtype=float)
        us = recent[US_INDEX].to_numpy(dtype=float)

        for etf, index in LOCAL_INDEX.items():
            x1 = recent[index].to_numpy(dtype=float) - us
            y = recent[etf].to_numpy(dtype=float)

            design = np.column_stack([np.ones(PAIRS), x1[:-1], oil[:-1]])
            response = y[1:]
            current = np.array([1.0, x1[-1], oil[-1]])

            complete = np.isfinite(design).all(axis=1) & np.isfinite(response)
            if int(complete.sum()) < PAIRS or not np.isfinite(current).all():
                continue

            coef = np.linalg.lstsq(design, response, rcond=None)[0]
            forecast = float(current @ coef)

            if forecast > 0.0:
                target[etf] = SLICE
            elif forecast < 0.0:
                target[etf] = -SLICE

        return target
