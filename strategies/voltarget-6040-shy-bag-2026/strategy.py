"""8% volatility-targeted 60/40 with a short-Treasury reserve.

Paper: Bag, R. (2026), "Behavioral Risk Management: Why Investors Abandon
Sound Drawdown Rules at the Worst Possible Time", Zenodo preprint.
doi:10.5281/zenodo.25087475

Rules (meta.json "rules"):
1. At each month-end decision date, form the daily return series of a constant
   60% SPY / 40% IEF mix over the last 63 sessions, using adjusted daily
   closes: each day's return is 0.6 x the SPY return plus 0.4 x the IEF return.
2. Estimate realised volatility as the standard deviation of those 63 daily
   returns, multiplied by sqrt(252).
3. Compute the scale factor s = min(1, 0.08 / realised volatility). There is
   no leverage, so s is at most 1.
4. Set target weights to SPY = 0.60 x s, IEF = 0.40 x s and SHY = 1 - s, so
   the portfolio is always fully invested.
5. Hold these weights until the next month-end, then recompute.

Implementation notes
* The last 64 closes give 63 daily returns. The standard deviation is the
  sample standard deviation (pandas default, ddof=1), the simplest reading.
* If realised volatility is zero, NaN or not computable (insufficient
  history), s = 1.
* rebalance = "M" calls weights on month-end sessions only (plus the engine's
  one forced initial decision, where the same rule is applied to the latest
  63 returns). Between month-ends the holdings drift with prices.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 63
TARGET_VOL = 0.08
W_SPY = 0.60
W_IEF = 0.40
ANNUALISATION = 252.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "SHY"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[["SPY", "IEF"]].iloc[-(WINDOW + 1):]
        rets = closes.pct_change().iloc[1:]
        mix = W_SPY * rets["SPY"] + W_IEF * rets["IEF"]

        scale = 1.0
        if len(mix) == WINDOW and not mix.isna().any():
            vol = float(mix.std()) * math.sqrt(ANNUALISATION)
            if math.isfinite(vol) and vol > 0.0:
                scale = min(1.0, TARGET_VOL / vol)

        return {
            "SPY": float(W_SPY * scale),
            "IEF": float(W_IEF * scale),
            "SHY": float(1.0 - scale),
        }
