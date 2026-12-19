"""Moving-average rule (vs TSMOM) on diversified futures.

Paper: Marshall, B. R., Nguyen, N. H. and Visaltanachoti, N. (2016), "Time
series momentum and moving average trading rules", Quantitative Finance.
doi:10.1080/14697688.2016.1205209

Rules (meta.json "rules"):
1. Universe: the 16 listed futures. At each month-end decision date, use the
   last session close of each month (back-adjusted front contract).
2. For each market compute the simple moving average of the last 12 month-end
   closes, including the current month-end close.
3. Signal: +1 if the current close is above the MA, -1 if it is below, 0 if
   data is missing.
4. Weights: each market gets signal / N, where N is the number of markets with
   a valid signal. Gross exposure is therefore at most 1, and any missing slice
   stays in cash.
5. Positions are held until the next month-end. The strategy is expected to be
   short or flat in a given market roughly 40-50% of the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the last row, so it is the "current month-end close".
  (The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for it.)
* A market has a valid signal only if its current close and its last 12
  month-end closes are all present (positive and finite). Otherwise its signal
  is 0 and it is not counted in N.
* The comparison uses the ratio close / MA (back-adjusted prices: levels are
  scaled, ratios are not). Ambiguity: a close exactly equal to its MA is neither
  above nor below, so its signal is 0; it still counts as valid in N (simplest
  reading of "N = markets with a valid signal").
* lookback = 300 sessions (about 14 months) always contains at least 12
  month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MA_MONTHS = 12


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "ZW=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("M")
        month_end = prices.groupby(periods).tail(1).iloc[:-1]
        month_end = pd.concat([month_end, prices.iloc[[-1]]])
        recent = month_end.iloc[-MA_MONTHS:]
        close = prices.iloc[-1]

        signals: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns or len(recent) < MA_MONTHS:
                continue
            col = recent[t]
            c = float(close[t])
            if col.isna().any() or not math.isfinite(c) or c <= 0.0 or (col <= 0.0).any():
                continue
            ma = float(col.mean())
            if not math.isfinite(ma) or ma <= 0.0:
                continue
            ratio = c / ma - 1.0
            signals[t] = 1.0 if ratio > 0.0 else (-1.0 if ratio < 0.0 else 0.0)

        n = len(signals)
        if n == 0:
            return {t: 0.0 for t in self.universe}
        return {t: float(signals.get(t, 0.0) / n) for t in self.universe}
