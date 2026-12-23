"""Long-short price momentum on S&P 500 stocks.

Paper: Tufan, C. and Sariçiçek, R. (2013), "Davranissal Finans Modelleri, Etkin
Piyasa Hipotezi ve Anomalilerine Iliskin Bir Degerlendirme", Trakya Universitesi
Sosyal Bilimler Dergisi. https://dergipark.org.tr/en/pub/trakyasobed/article/326178

Rules (meta.json "rules"):
1. At each month-end, take the current S&P 500 members that have a full price
   history for the formation window.
2. Signal: the return from the close 126 sessions ago to the close 21 sessions
   ago, which skips the most recent month.
3. Rank the stocks by this signal. Go long the top 20% in equal weight,
   totalling +1.0 of NAV.
4. Short the bottom 20% in equal weight, totalling -1.0 of NAV. Gross exposure
   is 2.0 and net exposure is about 0.
5. Hold until the next month-end, then recompute the ranks and rebalance fully.
   Stocks that leave the index drop out of the ranking.

Implementation notes
* "Full price history for the formation window" means a positive, non-NaN close
  on every one of the last 127 sessions (t-126 through t). Stocks with any
  missing price in that window are dropped.
* "126 sessions ago" is prices.iloc[-127] and "21 sessions ago" is
  prices.iloc[-22]; the decision date's close is iloc[-1].
* If fewer than 50 stocks are valid, no positions are held (extraction note).
* Each leg holds n = floor(20% of valid stocks) names: +1/n each on the long
  side and -1/n each on the short side. Ties in the signal are broken by ticker
  (alphabetical) so the result is deterministic.
* The engine's forced first decision is not a month-end; the same rule is
  applied there on the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 126      # sessions back to the start of the formation window
SKIP = 21            # most recent sessions skipped
QUANTILE = 0.20      # top / bottom fraction
MIN_STOCKS = 50      # minimum valid stocks to trade
LEG_WEIGHT = 1.0     # NAV per leg


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 140

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        valid = window.notna().all() & (window > 0).all()
        cols = [c for c in window.columns if bool(valid[c])]
        if len(cols) < MIN_STOCKS:
            return {}

        start = window[cols].iloc[0].astype(float)
        end = window[cols].iloc[-(SKIP + 1)].astype(float)
        signal = end / start - 1.0
        signal = signal[np.isfinite(signal.to_numpy())]
        if len(signal) < MIN_STOCKS:
            return {}

        table = pd.DataFrame({"signal": signal.to_numpy(), "ticker": list(signal.index)})
        ranked = table.sort_values(["signal", "ticker"], ascending=[False, True])
        tickers = list(ranked["ticker"])

        n = int(len(tickers) * QUANTILE)
        if n < 1:
            return {}
        longs = tickers[:n]
        shorts = tickers[-n:]

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = LEG_WEIGHT / n
        for t in shorts:
            out[str(t)] = -LEG_WEIGHT / n
        return out
