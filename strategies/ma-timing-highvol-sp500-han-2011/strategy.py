"""Moving-average timing of high-volatility stocks, hedged with SPY.

Paper: Han, Y., Yang, K. and Zhou, G. (2013), "A New Anomaly: The
Cross-Sectional Profitability of Technical Analysis", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109013000586

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, using adjusted daily
   closes. SPY is used only as a hedge.
2. Decide on the last session of each week.
3. For each stock, compute volatility as the standard deviation of its daily
   returns over the last 60 sessions. Drop stocks with missing data in that
   window.
4. Define the high-volatility group as the top quintile of stocks by that
   volatility. Let N be its number of stocks.
5. For each stock in the group, compute the simple 20-session moving average of
   the close, including today's close.
6. A stock in the group whose close is above its 20-day moving average gets a
   long weight of 1/N. All other stocks get 0, and the rest of the capital
   stays in cash.
7. Let L be the sum of the long weights. Set the SPY weight to -L, so the long
   book is hedged one-for-one in notional terms.
8. Gross exposure is at most 2L, which is at most 2. Expect the strategy to
   hold a stock roughly half the time.

Implementation notes
* Volatility uses the 60 daily returns from the last 61 closes up to and
  including the decision date (sample standard deviation, ddof=1). A stock needs
  all 61 closes priced; stocks with fewer are skipped.
* N = floor(number of eligible stocks / 5). Ranking is by volatility,
  highest first, with ties broken by ticker so the result is deterministic.
* If no stock in the group is above its moving average, the portfolio is all
  cash, with no SPY position.
* Stocks not returned get weight 0, so stocks that leave the long book are sold.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
VOL_WINDOW = 60
MA_WINDOW = 20
QUINTILE = 5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "W"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = [c for c in prices.columns if c != HEDGE]
        px = prices[stocks]
        window = px.iloc[-(VOL_WINDOW + 1):]
        if len(window) < VOL_WINDOW + 1:
            return {}

        valid = window.columns[window.notna().all()]
        rets = window[valid].pct_change().iloc[1:]
        vol = rets.std()
        vol = vol[np.isfinite(vol.to_numpy(dtype=float))]

        ranked = sorted(vol.index, key=lambda t: (-float(vol[t]), t))
        n = len(ranked) // QUINTILE
        if n == 0:
            return {}
        group = ranked[:n]

        recent = px[group].iloc[-MA_WINDOW:]
        ma = recent.mean()
        close = recent.iloc[-1]
        longs = [t for t in group if float(close[t]) > float(ma[t])]
        if not longs:
            return {}

        w = 1.0 / n
        out: dict[str, float] = {t: w for t in longs}
        out[HEDGE] = -w * len(longs)
        return out
