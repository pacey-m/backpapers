"""Price-based anomaly rank composite, long-short deciles.

Paper: Chen, A. Y. and Velikov, M. (2022), "Zeroing In on the Expected Returns
of Anomalies", Journal of Financial and Quantitative Analysis 58(3), 968-1004.
doi:10.1017/s0022109022000874

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (last session of each
   month), using adjusted daily closes.
2. Compute four signals per stock. (1) Momentum: return from 252 sessions ago
   to 21 sessions ago (12-1 months). (2) Short-term reversal: minus the return
   over the last 21 sessions. (3) 52-week-high proximity: close divided by the
   maximum close of the last 252 sessions. (4) Low volatility: minus the
   standard deviation of daily returns over the last 126 sessions.
3. Drop stocks with missing values for any signal. For each signal, rank
   stocks cross-sectionally, divide by the number of stocks and subtract 0.5,
   so each score lies in [-0.5, 0.5].
4. Composite score = simple average of the four rank scores, with equal weights.
5. Go long the top decile by composite score at equal weight, totalling +1.0.
   Go short the bottom decile at equal weight, totalling -1.0. Gross exposure
   is 2.0.
6. Rebalance monthly to these target weights. Trades execute at the next
   session's close under the engine convention. Hold for one month.

Implementation notes
* Row -1 is the decision date's close. "N sessions ago" is row -1-N, so
  momentum = close[-22] / close[-253] - 1 and reversal = -(close[-1] / close[-22] - 1).
* The 52-week high is the maximum of the last 252 closes (today included).
* Volatility is the sample standard deviation (ddof=1) of the last 126 daily
  returns (127 closes).
* A stock is used only if it has 253 valid, positive closes in the window
  (252 sessions plus 1); otherwise it is skipped (its signals are "missing").
* Ranks use the average method for ties (1..n), divided by n, minus 0.5.
* Decile size k = floor(n / 10), minimum 1. Ties in the composite are broken
  deterministically by ticker (alphabetical).
* The engine's forced first decision (not a month-end) is treated like any
  other decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_LONG = 252
MOM_SKIP = 21
REV_WINDOW = 21
HIGH_WINDOW = 252
VOL_WINDOW = 126
MIN_ROWS = MOM_LONG + 1
DECILE = 10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_ROWS:
            return {}
        window = prices.iloc[-MIN_ROWS:]
        valid = window.notna().all() & (window > 0).all()
        px = window.loc[:, valid]
        if px.shape[1] < 2:
            return {}

        close = px.iloc[-1]
        momentum = px.iloc[-1 - MOM_SKIP] / px.iloc[-1 - MOM_LONG] - 1.0
        reversal = -(close / px.iloc[-1 - REV_WINDOW] - 1.0)
        high_prox = close / px.iloc[-HIGH_WINDOW:].max()
        rets = px.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
        low_vol = -rets.std(ddof=1)

        signals = pd.DataFrame(
            {"mom": momentum, "rev": reversal, "high": high_prox, "vol": low_vol}
        ).replace([np.inf, -np.inf], np.nan).dropna()
        n = len(signals)
        if n < 2:
            return {}

        scores = signals.rank(method="average") / n - 0.5
        composite = scores.mean(axis=1)

        table = pd.DataFrame({"ticker": composite.index.astype(str), "score": composite.values})
        k = max(n // DECILE, 1)
        longs = table.sort_values(["score", "ticker"], ascending=[False, True]).iloc[:k]["ticker"]
        shorts = table.sort_values(["score", "ticker"], ascending=[True, True]).iloc[:k]["ticker"]

        out: dict[str, float] = {}
        for t in shorts:
            out[str(t)] = -1.0 / k
        for t in longs:
            out[str(t)] = 1.0 / k
        return out
