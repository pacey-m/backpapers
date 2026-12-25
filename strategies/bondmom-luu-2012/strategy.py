"""Time-series momentum in government bonds (US Treasury futures).

Paper: Luu, B. V. and Yu, P. (2012), "Momentum in Government-Bond Markets",
The Journal of Fixed Income 22(2). doi:10.3905/jfi.2012.22.2.072

Rules (meta.json "rules"):
1. Trade four futures: ZT=F, ZF=F, ZN=F and ZB=F. Decide on the last session of
   each month.
2. For each future, take month-end closes of its back-adjusted price series. The
   momentum signal is the latest month-end close divided by the month-end close
   12 months earlier, minus 1.
3. The direction is +1 (long) if the signal is above zero, -1 (short) if it is
   below zero, and 0 if it is exactly zero.
4. For each future, estimate annualised volatility as the standard deviation of
   its last 63 daily returns times the square root of 252.
5. The weight of each future is direction x (1/4) x (5% / its annualised
   volatility), so that each market contributes a similar amount of risk.
6. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so that it equals 2.
7. A future without 12 months of month-end history or 63 daily returns, or with
   zero volatility, gets weight 0; the divisor stays 4.
8. Weights are notional futures exposure; positions are held until the next
   month-end rebalance.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. The signal needs 13 month-end values (the latest and the one 12
  months earlier). On the engine's one forced initial decision, which is not a
  month-end, the latest close stands in for the current month-end close.
* Daily returns are simple percentage changes over the non-missing closes. The
  standard deviation is the sample one (ddof=1).
* lookback = 300 sessions covers the 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
VOL_WINDOW = 63
ANNUALISATION = 252
VOL_BUDGET = 0.05
N_MARKETS = 4
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ZT=F", "ZF=F", "ZN=F", "ZB=F"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weights = {t: 0.0 for t in self.universe}
        for ticker in self.universe:
            close = prices[ticker].dropna()
            month_end = close.groupby(close.index.to_period("M")).last()
            returns = close.pct_change().dropna()
            if len(month_end) < MOMENTUM_MONTHS + 1 or len(returns) < VOL_WINDOW:
                continue

            signal = float(month_end.iloc[-1] / month_end.iloc[-1 - MOMENTUM_MONTHS] - 1.0)
            vol = float(returns.iloc[-VOL_WINDOW:].std()) * math.sqrt(ANNUALISATION)
            if not math.isfinite(signal) or not math.isfinite(vol) or vol <= 0.0:
                continue

            if signal > 0.0:
                direction = 1.0
            elif signal < 0.0:
                direction = -1.0
            else:
                direction = 0.0
            weights[ticker] = direction * (1.0 / N_MARKETS) * (VOL_BUDGET / vol)

        gross = sum(abs(w) for w in weights.values())
        if gross > MAX_GROSS:
            weights = {t: w * MAX_GROSS / gross for t, w in weights.items()}
        return weights
