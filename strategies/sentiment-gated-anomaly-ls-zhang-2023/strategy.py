"""Sentiment-gated momentum long-short (proxy for Australian sentiment anomalies).

Paper: Zhang, X., Bissoondoyal-Bheenick, E. and Zhong, A. (2023), "Investor
sentiment and stock market anomalies in Australia", International Review of
Economics & Finance. doi:10.1016/j.iref.2023.03.024

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date (point in time).
   Drop stocks with missing prices over the lookback window.
2. Sentiment proxy: at each month-end, take the 21-session average of ^VIX
   closes and the median of ^VIX closes over the past 252 sessions. Sentiment
   is HIGH if the 21-session average is below that median, otherwise LOW.
3. Anomaly signal: for each stock, momentum = close 21 sessions ago divided by
   close 252 sessions ago, minus 1 (12-1 month momentum, skipping the most
   recent month).
4. If sentiment is LOW, set all weights to 0 (cash).
5. If sentiment is HIGH, rank stocks by momentum. Go long the top decile with
   equal weights summing to +0.5, and short the bottom decile with equal
   weights summing to -0.5. Gross exposure is 1.0.
6. Rebalance monthly at the last session of the month. Trades execute at the
   next session's close.

Implementation notes
* lookback = 253 sessions: the decision date's close plus 252 before it, so
  "close 252 sessions ago" is prices.iloc[-253] and "21 sessions ago" is
  prices.iloc[-22]. The VIX median uses the last 252 closes, the average the
  last 21.
* A stock is valid only if it has a positive price on every one of the 253
  rows (full history, no NaN). If fewer than 50 stocks are valid, or the VIX
  data is missing, the strategy holds cash.
* Decile size k = floor(n / 10), minimum 1. Ties in momentum are broken by
  ticker (alphabetical) for determinism.
* ^VIX is a signal only and always gets weight 0 (it is never named in the
  returned weights). Returning {} means all positions are closed (cash).
* The engine's forced first decision is not a month-end; the same rules are
  applied to it using the latest close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
MOM_LONG = 252      # close 252 sessions ago
MOM_SKIP = 21       # close 21 sessions ago
VIX_AVG = 21
VIX_MEDIAN = 252
LEG = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500", "^VIX"]
    rebalance = "M"
    lookback = MOM_LONG + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_LONG + 1 or VIX not in prices.columns:
            return {}

        # Sentiment proxy from VIX.
        vix = prices[VIX].iloc[-VIX_MEDIAN:]
        if vix.isna().any():
            return {}
        avg21 = float(vix.iloc[-VIX_AVG:].mean())
        median252 = float(vix.median())
        if not avg21 < median252:
            return {}  # LOW sentiment: cash

        # Valid stocks: full, positive price history over the window.
        stocks = prices.drop(columns=[VIX]).iloc[-(MOM_LONG + 1):]
        valid = stocks.notna().all() & (stocks > 0).all()
        stocks = stocks.loc[:, valid]
        n = stocks.shape[1]
        if n < MIN_STOCKS:
            return {}

        mom = stocks.iloc[-(MOM_SKIP + 1)] / stocks.iloc[-(MOM_LONG + 1)] - 1.0
        table = pd.DataFrame({"ticker": mom.index.astype(str), "mom": mom.to_numpy()})
        k = max(1, n // 10)

        top = table.sort_values(["mom", "ticker"], ascending=[False, True]).head(k)
        bottom = table.sort_values(["mom", "ticker"], ascending=[True, True]).head(k)

        w_each = LEG / k
        out: dict[str, float] = {}
        for t in top["ticker"]:
            out[t] = float(w_each)
        for t in bottom["ticker"]:
            out[t] = float(-w_each)
        return out
