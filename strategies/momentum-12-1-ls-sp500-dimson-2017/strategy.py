"""Long-Run Factor Evidence: 12-1 momentum long-short on S&P 500 stocks.

Paper: Dimson, E., Marsh, P. and Staunton, M. (2017), "Factor-Based Investing:
The Long-Term Evidence", The Journal of Portfolio Management 43(5), 15-37.
doi:10.3905/jpm.2017.43.5.015

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide on
   the last session of each month.
2. For each stock with at least 253 sessions of history, compute the momentum
   signal as close[t-21] / close[t-252] - 1, which is the return over the prior
   12 months skipping the most recent month.
3. Rank stocks by this signal. Long the top third and short the bottom third,
   each stock at equal weight.
4. Long leg total weight is +1.0 and short leg total weight is -1.0 (gross
   exposure 2.0, net 0). Stocks in the middle third get weight 0.
5. Rebalance fully to these target weights each month-end. Stocks without
   enough history are excluded.

Implementation notes
* close[t] is the last row of ``prices``; close[t-21] is row -22 and
  close[t-252] is row -253, so the window needs 253 rows (lookback = 260).
* "At least 253 sessions of history" is read as: a non-NaN, positive close at
  both t-252 and t-21. A stock that listed inside the window has NaN at t-252
  and is excluded. Stocks with a NaN signal are excluded.
* Each leg holds floor(n / 3) names, n = number of stocks with a valid signal.
  Ties are broken deterministically by ticker (alphabetical order first).
* Each name gets 1/k (long) or -1/k (short). The weights are multiplied by
  (1 - 1e-12) so floating-point rounding can never push gross exposure above
  the engine's 2.0 cap; the effect on the backtest is nil.
* The forced first decision (not a month-end) uses the same rule.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # sessions in the skipped most recent month
LONG_WINDOW = 252  # sessions in twelve months
LEG_GROSS = 1.0
SAFETY = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_WINDOW + 1:
            return {}
        recent = prices.iloc[-(SKIP + 1)]
        past = prices.iloc[-(LONG_WINDOW + 1)]
        valid = recent.notna() & past.notna() & (past > 0) & (recent > 0)
        signal = (recent[valid] / past[valid] - 1.0).dropna()
        n = len(signal)
        k = n // 3
        if k == 0:
            return {}
        ordered = signal.sort_index().sort_values(ascending=False, kind="mergesort")
        w = LEG_GROSS / k * SAFETY
        out: dict[str, float] = {}
        for ticker in ordered.index[:k]:
            out[str(ticker)] = float(w)
        for ticker in ordered.index[-k:]:
            out[str(ticker)] = float(-w)
        return out
