"""Business-cycle-conditioned momentum and reversal (price-proxy states).

Paper: Gómez Cram, R. (2021), "Late to Recessions: Stocks and the Business
Cycle", The Journal of Finance. doi:10.1111/jofi.13100

Rules (meta.json "rules"):
1. Decide at each month-end (last session of the month); trades execute at the
   next session's close.
2. Recession proxy (price-based replacement for the paper's macro state-space
   model): ON if SPY's close is below its 200-session simple moving average AND
   SPY's 126-session return is negative. Otherwise OFF (expansion).
3. If ON (momentum mode): for every current S&P 500 member with a full price
   history, compute the return from 252 sessions ago to 21 sessions ago (12-1
   momentum). Go long the top 20% of stocks and short the bottom 20%,
   equal-weighted.
4. If OFF (reversal mode): for each member compute the past 21-session return.
   Go long the bottom 20% (losers) and short the top 20% (winners),
   equal-weighted.
5. Weights: long leg sums to +0.5 and short leg to -0.5 (dollar neutral, gross
   exposure 1). SPY weight is always 0. Stocks with missing data are excluded.
6. The book is fully replaced at each month-end by the new target weights.

Implementation notes
* If SPY has fewer than 252 priced sessions in the window, hold cash.
* "Full price history" means no NaN over the rows the signal needs: 253 rows
  (momentum: close 21 sessions ago over close 252 sessions ago) or 22 rows
  (reversal: latest close over close 21 sessions ago). Non-finite signals are
  dropped.
* Both legs have the same size n = floor(20% of eligible stocks); if n < 5,
  hold cash. Ties are broken deterministically by ticker (stable sort on a
  ticker-sorted index).
* Stocks not in the new target get weight 0 (the book is fully replaced).
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
SMA_WINDOW = 200
TREND_RET = 126
MIN_SPY_HISTORY = 252
MOM_LONG = 252
MOM_SKIP = 21
REV_WINDOW = 21
QUANTILE = 0.20
MIN_LEG = 5
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = prices[SIGNAL].dropna()
        if len(spy) < MIN_SPY_HISTORY:
            return {SIGNAL: 0.0}
        sma = float(spy.iloc[-SMA_WINDOW:].mean())
        ret126 = float(spy.iloc[-1] / spy.iloc[-(TREND_RET + 1)] - 1.0)
        recession = float(spy.iloc[-1]) < sma and ret126 < 0.0

        stocks = prices.drop(columns=[SIGNAL])
        if recession:
            rows = MOM_LONG + 1
            if len(stocks) < rows:
                return {SIGNAL: 0.0}
            window = stocks.iloc[-rows:]
            signal = window.iloc[-(MOM_SKIP + 1)] / window.iloc[0] - 1.0
        else:
            rows = REV_WINDOW + 1
            window = stocks.iloc[-rows:]
            signal = window.iloc[-1] / window.iloc[0] - 1.0

        valid = window.notna().all()
        signal = signal[valid].astype(float)
        signal = signal[np.isfinite(signal.to_numpy())]

        n = int(len(signal) * QUANTILE)
        if n < MIN_LEG:
            return {SIGNAL: 0.0}

        ranked = signal.sort_index().sort_values(kind="mergesort")
        bottom = list(ranked.index[:n])
        top = list(ranked.index[-n:])
        if recession:
            longs, shorts = top, bottom
        else:
            longs, shorts = bottom, top

        w = LEG_GROSS / n
        out: dict[str, float] = {SIGNAL: 0.0}
        for t in longs:
            out[str(t)] = float(w)
        for t in shorts:
            out[str(t)] = float(-w)
        return out
