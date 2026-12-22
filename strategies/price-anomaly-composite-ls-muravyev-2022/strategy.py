"""Price-based anomaly composite, long-short in S&P 500 stocks.

Paper: Muravyev, D., Pearson, N. D. and Pollet, J. M. (2022), "Anomalies and
Their Short-Sale Costs", The Journal of Finance. doi:10.1111/jofi.13501

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, using the adjusted
   daily closes provided.
2. Decision on the last session of each month. Use only stocks with at least
   253 sessions of valid prices.
3. Compute four signals per stock. (1) Momentum: close[t-21]/close[t-252]-1.
   (2) Short-term reversal: minus (close[t]/close[t-21]-1). (3) Low volatility:
   minus the standard deviation of daily returns over the last 120 sessions.
   (4) 52-week-high proximity: close[t] divided by the maximum close over the
   last 252 sessions.
4. Convert each signal to a cross-sectional percentile rank (higher = more
   attractive) and average the four ranks into a composite score.
5. Go long the top 10% of stocks by composite score at equal weight, with total
   long weight +1.0.
6. Short the bottom 10% at equal weight, with total short weight -1.0. Gross
   exposure is 2 and net exposure is about 0.
7. No cash is needed. Rebalance fully every month, so positions are replaced by
   the new targets. The engine charges no borrow fee.

Implementation notes
* "At least 253 sessions of valid prices" is read as: the last 253 rows of the
  window (t-252 .. t) are all present and positive. Other stocks are skipped.
* close[t] is the last row, close[t-21] is iloc[-22], close[t-252] is
  iloc[-253]. The 52-week high is the max over the last 252 closes (including
  t). Volatility is the sample standard deviation (ddof=1) of the 120 daily
  returns computed from the last 121 closes.
* Each signal is ranked (pct=True, average ties) over the stocks where it is
  finite. A stock needs all four ranks to get a composite score.
* Each leg holds max(1, floor(10% of scored stocks)) names. Ties in the
  composite are broken by ticker (alphabetical) so the output is deterministic.
* With fewer than 50 scored stocks, the strategy holds nothing.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253          # sessions t-252 .. t
MOM_SKIP = 21
VOL_WINDOW = 120
HIGH_WINDOW = 252
DECILE = 0.10
MIN_STOCKS = 50
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        valid = window.notna().all() & (window > 0).all()
        px = window.loc[:, valid]
        if px.shape[1] < MIN_STOCKS:
            return {}

        close_t = px.iloc[-1]
        close_21 = px.iloc[-(MOM_SKIP + 1)]
        close_252 = px.iloc[-HISTORY]
        rets = px.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]

        signals = pd.DataFrame({
            "mom": close_21 / close_252 - 1.0,
            "rev": -(close_t / close_21 - 1.0),
            "lowvol": -rets.std(),
            "high": close_t / px.iloc[-HIGH_WINDOW:].max(),
        }).replace([np.inf, -np.inf], np.nan)

        ranks = signals.rank(pct=True)
        composite = ranks.mean(axis=1, skipna=False).dropna()
        n_scored = len(composite)
        if n_scored < MIN_STOCKS:
            return {}

        n_leg = max(1, int(math.floor(DECILE * n_scored)))
        table = pd.DataFrame({"score": composite, "ticker": composite.index.astype(str)})
        longs = table.sort_values(["score", "ticker"], ascending=[False, True]).index[:n_leg]
        shorts = table.sort_values(["score", "ticker"], ascending=[True, True]).index[:n_leg]

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = LEG_WEIGHT / n_leg
        for t in shorts:
            out[str(t)] = -LEG_WEIGHT / n_leg
        return out
