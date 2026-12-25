"""Time-series momentum in commodity futures.

Paper: Luu, B. V. and Yu, P. (2012), "Momentum in Government-Bond Markets",
The Journal of Fixed Income 22(2). doi:10.3905/jfi.2012.22.2.072
(The paper studies government bonds; applying the idea to commodity futures is
an extension, see meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: the 12 front-contract commodity futures CL=F, NG=F, GC=F, SI=F,
   HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, KT=F, YO=F. Decisions are made on the
   last session of each month.
2. Month-end price: for each market, the last available back-adjusted close in
   each calendar month, with the decision date's close serving as the current
   month-end.
3. Signal: the 12-month return is the current month-end close divided by the
   month-end close 12 months earlier, minus 1. The signal is +1 (long) if this
   return is positive, -1 (short) if negative and 0 if exactly zero.
4. Volatility: the sample standard deviation of the last 60 daily simple returns
   up to and including the decision date, multiplied by the square root of 252.
5. A market is eligible only if it has the month-end close 12 months earlier,
   60 daily returns and a volatility above zero.
6. Sizing: each eligible market gets an inverse-volatility share equal to
   (1 / its volatility) divided by the sum of (1 / volatility) over all eligible
   markets. Its target weight is the signal times that share.
7. Gross notional exposure (the sum of absolute weights) is therefore 100% of
   NAV, or slightly less if a signal is zero. No further volatility targeting,
   leverage or per-market cap is applied, and net exposure may be anywhere
   between fully long and fully short.
8. Weights are held until the next month-end decision. Ineligible markets have
   zero weight.

Implementation notes
* Month-end closes and daily returns use each market's non-missing closes. The
  reference price is in the calendar month 12 months before the decision month.
* The current month-end close is the last available close in the decision
  month. A market with no close in that month is treated as ineligible.
* A market whose volatility is not finite is also treated as ineligible.
* A market with a zero signal is still eligible, so it counts in the sum of
  inverse volatilities.
* The engine's forced initial decision need not be a month-end; its close stands
  in for the current month-end.
* lookback = 300 sessions always reaches the month-end 12 months earlier.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
VOL_WINDOW = 60
SESSIONS_PER_YEAR = 252


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F",
        "ZS=F", "ZW=F", "LE=F", "HE=F", "KT=F", "YO=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        current_month = ctx.date.to_period("M")
        reference_month = current_month - MOMENTUM_MONTHS

        signals: dict[str, float] = {}
        inverse_vols: dict[str, float] = {}
        for ticker in self.universe:
            close = prices[ticker].dropna()
            month_end = close.groupby(close.index.to_period("M")).last()
            if current_month not in month_end.index or reference_month not in month_end.index:
                continue

            daily = close.pct_change().dropna().iloc[-VOL_WINDOW:]
            if len(daily) < VOL_WINDOW:
                continue
            vol = float(daily.std(ddof=1)) * math.sqrt(SESSIONS_PER_YEAR)
            if not math.isfinite(vol) or vol <= 0.0:
                continue

            momentum = float(month_end.loc[current_month] / month_end.loc[reference_month]) - 1.0
            signals[ticker] = float(np.sign(momentum))
            inverse_vols[ticker] = 1.0 / vol

        total = sum(inverse_vols.values())
        target = {ticker: 0.0 for ticker in self.universe}
        for ticker, inverse_vol in inverse_vols.items():
            target[ticker] = signals[ticker] * inverse_vol / total
        return target
