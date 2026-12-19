"""Threshold risk-return trading on intraday crypto (EWMA proxy).

Paper: Czellar, V. and Iyidogan, E. (2026), "Multifractal Cryptocurrencies",
Journal of Business and Economic Statistics. doi:10.1080/07350015.2026.2776107

Rules (meta.json "rules"):
1. Use 60-minute bars for BTC-USD, ETH-USD and LTC-USD. The function is called
   every hour at UTC times 01:00 to 23:00 plus 'close' (24 decisions per day).
   Orders fill one minute later.
2. For each coin compute hourly log returns from bar closes.
3. Drift = mean of the last 24 hourly returns. Vol = EWMA standard deviation of
   hourly returns, with lambda 0.97 over the last 500 hours, as a forecast of
   the next-hour volatility.
4. Score z = Drift / Vol * sqrt(24).
5. If z > 1.0 the target is long, if z < -1.0 the target is short, otherwise
   flat. In between, hold nothing.
6. Each coin gets weight sign * (1/3) of NAV, so gross exposure is at most 1.
   Unused capital stays in cash.
7. Positions are recomputed every decision time. Expect the strategy to be flat
   in a substantial fraction of hours.

Implementation notes
* lookback = 501 hourly bars gives the 500 hourly log returns for the EWMA.
* EWMA variance (RiskMetrics style, zero mean): weights lambda^k on the k-th
  most recent squared return (k = 0 for the latest), over at most the last 500
  returns, normalised to sum to one. Vol is its square root.
* A coin with fewer than 100 valid hourly returns in the window (or zero vol)
  gets no position, as suggested by the extraction notes.
* The target (long/short/flat) is recomputed at every decision. When a coin's
  target side equals the side already held, its position is kept (``None``)
  instead of being re-sent at exactly 1/3, so drift is not rebalanced every
  hour at 25 bps per unit traded; changes of side, entries and exits trade to
  sign * 1/3 or 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DRIFT_HOURS = 24
EWMA_HOURS = 500
LAMBDA = 0.97
THRESHOLD = 1.0
MIN_RETURNS = 100
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = [f"{h:02d}:00" for h in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["close"]
    lookback = EWMA_HOURS + 1

    def _signal(self, closes: pd.Series) -> int:
        px = closes.dropna()
        px = px[px > 0]
        rets = np.log(px.to_numpy(dtype=float))
        rets = np.diff(rets)
        rets = rets[np.isfinite(rets)]
        if len(rets) < MIN_RETURNS:
            return 0
        drift = float(np.mean(rets[-DRIFT_HOURS:]))
        r = rets[-EWMA_HOURS:]
        w = LAMBDA ** np.arange(len(r))[::-1]
        var = float(np.sum(w * r * r) / np.sum(w))
        if not np.isfinite(var) or var <= 0.0:
            return 0
        z = drift / math.sqrt(var) * math.sqrt(DRIFT_HOURS)
        if z > THRESHOLD:
            return 1
        if z < -THRESHOLD:
            return -1
        return 0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        for t in self.universe:
            sign = self._signal(prices[t]) if t in prices.columns else 0
            held = ctx.holdings.get(t, 0.0)
            held_sign = 1 if held > 0 else (-1 if held < 0 else 0)
            if sign != 0 and sign == held_sign:
                out[t] = None
            else:
                out[t] = float(sign) * SLICE
        return out
