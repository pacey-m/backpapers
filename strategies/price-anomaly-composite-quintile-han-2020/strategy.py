"""Price-based anomaly composite long-short (Korean anomalies study, on the S&P 500).

Paper: Han, M., Lee, D.-H. and Kang, H.-G. (2020), "Market anomalies in the
Korean stock market", Journal of Derivatives and Quantitative Studies.
doi:10.1108/jdqs-03-2020-0004

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (last session of each
   month), using adjusted daily closes.
2. For each stock compute four signals: (a) momentum = close[t-21]/close[t-252]-1
   (12-1 month return); (b) reversal = -(close[t]/close[t-21]-1), so recent
   losers score high; (c) 52-week-high nearness = close[t]/max(close over the
   last 252 sessions); (d) low volatility = -(standard deviation of daily
   returns over the last 126 sessions).
3. Drop stocks lacking the full 252 sessions of history or with missing prices.
4. Convert each signal to a cross-sectional percentile rank (0 to 1) and average
   the four ranks with equal weight to get the composite score.
5. Go long the top quintile by composite score, equal-weighted, with total long
   weight +1.0.
6. Go short the bottom quintile, equal-weighted, with total short weight -1.0.
7. Gross exposure is 2.0 and net exposure is about 0. Rebalance fully each
   month-end; trades fill at the next close.

Implementation notes
* The signal window is the last 253 rows (t and the 252 sessions before it, so
  close[t-252] exists). A stock is used only if all 253 closes in that window
  are present and positive; anything else is dropped (rule 3).
* close[t-k] is the row k sessions before the decision row. The 52-week high is
  the maximum of the last 252 closes, including t. Volatility is the sample
  standard deviation (ddof=1) of the last 126 daily returns.
* Percentile ranks use pandas rank(pct=True) (ties get the average rank).
* Quintile size = max(1, floor(n/5)) stocks per side. Ties in the composite
  score are broken by ticker so the result is deterministic.
* If fewer than 50 stocks are valid, the portfolio is flat (all zero weights).
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 253          # t plus the 252 sessions before it
MOM_SKIP = 21         # momentum ends at t-21
MOM_START = 252       # momentum starts at t-252
REV_DAYS = 21
HIGH_DAYS = 252
VOL_DAYS = 126
MIN_STOCKS = 50
LONG_TOTAL = 1.0
SHORT_TOTAL = -1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:]
        valid = window.notna().all() & (window > 0).all()
        px = window.loc[:, valid]
        if px.shape[1] < MIN_STOCKS:
            return {}

        close_t = px.iloc[-1]
        momentum = px.iloc[-1 - MOM_SKIP] / px.iloc[-1 - MOM_START] - 1.0
        reversal = -(close_t / px.iloc[-1 - REV_DAYS] - 1.0)
        nearness = close_t / px.iloc[-HIGH_DAYS:].max()
        rets = px.iloc[-(VOL_DAYS + 1):].pct_change().iloc[1:]
        low_vol = -rets.std(ddof=1)

        signals = pd.DataFrame(
            {"mom": momentum, "rev": reversal, "high": nearness, "vol": low_vol}
        ).replace([np.inf, -np.inf], np.nan).dropna()
        n = len(signals)
        if n < MIN_STOCKS:
            return {}

        score = signals.rank(pct=True).mean(axis=1)
        table = pd.DataFrame({"score": score.to_numpy(), "ticker": score.index.astype(str)})
        table = table.sort_values(["score", "ticker"], ascending=[False, True])
        k = max(1, n // 5)
        longs = list(table["ticker"].iloc[:k])
        shorts = list(table["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LONG_TOTAL / k
        for t in shorts:
            out[t] = SHORT_TOTAL / k
        return out
