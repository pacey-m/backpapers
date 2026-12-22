"""Skewness-amplified momentum short leg (price-only proxy).

Paper: Kumar, A., Motahari, M. and Taffler, R. (2023), "Skewness Sentiment and
Market Anomalies", Management Science. doi:10.1287/mnsc.2023.4898

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide on
   the last session of each month.
2. Momentum signal: each stock's total return from 252 sessions ago to 21
   sessions ago (12-1 month). Skip stocks lacking this history.
3. Skewness proxy MAXRET: the maximum daily simple return over the last 21
   sessions.
4. Long leg: the top 20% of stocks by momentum, equal weighted, total weight
   +1.0, with no skewness filter.
5. Short leg: take the bottom 20% of stocks by momentum, and keep only those
   whose MAXRET is above the cross-sectional median MAXRET of all eligible
   stocks. Equal weight them to total weight -1.0. If fewer than 10 stocks
   qualify, hold no short leg and scale the long leg to +0.5.
6. Gross exposure is about 2 and net about 0. Hold until the next month-end
   rebalance.

Implementation notes
* The decision date's close is row -1, so "252 sessions ago" is row -253 and
  "21 sessions ago" is row -22: momentum = close[-22] / close[-253] - 1.
* MAXRET = max of the last 21 daily simple returns (closes -22 .. -1), computed
  as close / previous close - 1 with no filling.
* Eligible stocks have a positive, non-NaN close at row -253 and at each of the
  last 22 rows; all others are skipped (dropped, per the extraction notes).
* "Top/bottom 20%" = floor(0.2 * number of eligible stocks) names (at least 1).
  Ties in momentum are broken by ticker (alphabetical) for determinism.
* The MAXRET median is taken over all eligible stocks; a short candidate must be
  strictly above it.
* If the window has fewer than 253 rows (should not happen), hold nothing.
* The engine's forced first decision is not a month-end; the same rules apply
  using the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_START = 253      # row offset of the close 252 sessions ago
MOM_END = 22         # row offset of the close 21 sessions ago
MAX_WINDOW = 21      # daily returns used for MAXRET
QUANTILE = 0.20
MIN_SHORTS = 10
LONG_TOTAL = 1.0
SHORT_TOTAL = -1.0
LONG_ONLY_TOTAL = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_START:
            return {}

        recent = prices.iloc[-(MAX_WINDOW + 1):]
        start = prices.iloc[-MOM_START]
        ok = (start > 0) & (recent > 0).all(axis=0)
        ok = ok & start.notna() & recent.notna().all(axis=0)
        tickers = [str(c) for c in prices.columns[ok.to_numpy()]]
        if not tickers:
            return {}

        mom = prices[tickers].iloc[-MOM_END] / start[tickers] - 1.0
        rets = (recent[tickers] / recent[tickers].shift(1) - 1.0).iloc[1:]
        maxret = rets.max(axis=0)

        table = pd.DataFrame(
            {"ticker": tickers, "mom": mom.to_numpy(), "maxret": maxret.to_numpy()}
        )
        n = len(table)
        k = max(1, int(math.floor(QUANTILE * n)))

        longs = table.sort_values(["mom", "ticker"], ascending=[False, True]).head(k)
        losers = table.sort_values(["mom", "ticker"], ascending=[True, True]).head(k)
        median_max = float(table["maxret"].median())
        shorts = losers[losers["maxret"] > median_max]

        out: dict[str, float] = {}
        if len(shorts) >= MIN_SHORTS:
            long_total = LONG_TOTAL
            w_short = SHORT_TOTAL / len(shorts)
            for t in shorts["ticker"]:
                out[str(t)] = float(w_short)
        else:
            long_total = LONG_ONLY_TOTAL

        w_long = long_total / len(longs)
        for t in longs["ticker"]:
            out[str(t)] = float(w_long)
        return out
