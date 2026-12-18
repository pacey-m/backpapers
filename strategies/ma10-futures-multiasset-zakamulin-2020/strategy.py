"""10-month moving-average long/short trend on multi-asset futures.

Paper: Zakamulin, V. and Giner, J. (2020), "Trend following with momentum
versus moving averages: a tale of differences", Quantitative Finance.
doi:10.1080/14697688.2020.1716057

Rules (meta.json "rules"):
1. At each month-end session, take for each of the 9 futures the back-adjusted
   close on that day and on the previous 9 month-end sessions (10 month-end
   prices in total).
2. Compute the simple average of those 10 month-end closes. Signal = +1 if the
   current close is strictly above that average, otherwise -1.
3. Estimate each market's volatility as the standard deviation of daily returns
   over the last 60 sessions.
4. Raw weight = signal / volatility. Scale all raw weights so the sum of
   absolute weights equals 1.5 (gross leverage 1.5). If any market lacks data,
   drop it and rescale.
5. Targets are applied through the monthly rebalance; the engine trades at the
   next session's close. No cash interest is assumed.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the last row and so the "current month-end close".
  The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for it.
* The moving average compares a market's close with the average of its own
  (back-adjusted, proportionally scaled) closes, so it uses no cross-ticker
  price levels.
* Volatility is the sample standard deviation (ddof=1) of the last 60 daily
  returns (61 closes). It is not annualised, which does not matter because the
  weights are rescaled to a gross of 1.5.
* "Lacks data" means: fewer than 10 month-end closes, fewer than 61 closes for
  the volatility, any NaN in the values used, or a zero/non-finite volatility.
  Such a market gets weight 0 and the others are rescaled to gross 1.5. If no
  market is usable, the portfolio is flat.
* lookback = 260 sessions (about 12 months) always contains at least 10
  month-ends and 61 closes.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
VOL_WINDOW = 60
GROSS = 1.5


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "GC=F", "HG=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        raw: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            closes = prices[t]
            me = month_end[t].iloc[-SMA_MONTHS:]
            recent = closes.iloc[-(VOL_WINDOW + 1):]
            if len(me) < SMA_MONTHS or len(recent) < VOL_WINDOW + 1:
                continue
            if me.isna().any() or recent.isna().any():
                continue
            close = float(closes.iloc[-1])
            sma = float(me.mean())
            vol = float(recent.pct_change().iloc[1:].std())
            if not (math.isfinite(close) and math.isfinite(sma) and math.isfinite(vol)) or vol <= 0.0:
                continue
            signal = 1.0 if close > sma else -1.0
            raw[t] = signal / vol

        total = sum(abs(w) for w in raw.values())
        out = {t: 0.0 for t in self.universe}
        if total <= 0.0 or not math.isfinite(total):
            return out
        for t, w in raw.items():
            out[t] = float(GROSS * w / total)
        return out
