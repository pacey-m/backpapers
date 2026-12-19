"""Price-based anomaly composite long-short (q-factor anomaly set).

Paper: Hou, K., Xue, C. and Zhang, L. (2015), "Digesting Anomalies: An
Investment Approach", Review of Financial Studies 28(3), 650-705.
doi:10.1093/rfs/hhu068

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each month-end decision date
   (point-in-time). Use adjusted daily closes.
2. At each month-end (last session of the month), for every member with at
   least 252 sessions of history, compute four signals.
3. Signal 1, momentum: return from the close 252 sessions ago to the close
   21 sessions ago (skips the latest month). Higher is better.
4. Signal 2, short-term reversal: minus the return over the last 21 sessions.
   Higher (a poorer last month) is better.
5. Signal 3, low volatility: minus the standard deviation of daily returns
   over the last 126 sessions. Higher (lower vol) is better.
6. Signal 4, 52-week-high nearness: the current close divided by the maximum
   close of the last 252 sessions. Higher is better.
7. For each signal, convert the values into cross-sectional percentile ranks
   from 0 to 1. The composite score is the simple average of the four ranks.
8. Go long the top 10% of stocks by composite score, equal-weighted, with
   total long weight +0.5. Go short the bottom 10%, equal-weighted, with total
   short weight -0.5. Gross exposure is 1.0 and the strategy is dollar-neutral.
9. Hold until the next month-end, then recompute all signals and rebalance.
   Stocks with missing data are excluded that month.

Implementation notes
* "The close N sessions ago" is the row N places before the decision date's
  row (prices.iloc[-1 - N]). So a stock needs 253 consecutive priced closes
  (the current close plus 252 before it); a stock with any NaN in that window
  is excluded ("missing data"), and only stocks with all four signals are ranked.
* The 252-session maximum uses the last 252 closes, the current one included.
  Volatility is the sample standard deviation (ddof=1) of the 126 daily
  returns computed from the last 127 closes.
* Percentile ranks use pandas rank(pct=True) (average for ties).
* Tail size: floor(10% of the ranked stocks), at least 1. Ties in the composite
  score are broken by ticker (alphabetical) for determinism.
* If fewer than 2 stocks can be ranked (never in practice), the portfolio is
  flat. The engine's forced first decision is not a month-end; the same rules
  are applied on it.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_START = 252     # momentum: close 252 sessions ago ...
SKIP = 21           # ... to the close 21 sessions ago; reversal window
VOL_WINDOW = 126    # daily returns for the volatility signal
HIGH_WINDOW = 252   # closes for the 52-week high
TAIL = 0.10
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        need = MOM_START + 1
        if len(prices) < need:
            return {}
        window = prices.iloc[-need:]
        valid = window.columns[window.notna().all() & (window > 0).all()]
        px = window[valid]
        if px.shape[1] < 2:
            return {}

        close = px.iloc[-1]
        mom = px.iloc[-1 - SKIP] / px.iloc[-1 - MOM_START] - 1.0
        rev = -(close / px.iloc[-1 - SKIP] - 1.0)
        rets = px.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
        low_vol = -rets.std()
        near_high = close / px.iloc[-HIGH_WINDOW:].max()

        signals = pd.DataFrame(
            {"mom": mom, "rev": rev, "vol": low_vol, "high": near_high}
        ).replace([np.inf, -np.inf], np.nan).dropna()
        if len(signals) < 2:
            return {}

        score = signals.rank(pct=True).mean(axis=1)
        ordered = sorted(score.items(), key=lambda kv: (-float(kv[1]), str(kv[0])))
        n = max(1, int(math.floor(TAIL * len(ordered))))
        n = min(n, len(ordered) // 2)

        longs = [t for t, _ in ordered[:n]]
        shorts = [t for t, _ in ordered[-n:]]
        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = SIDE_WEIGHT / n
        for t in shorts:
            out[str(t)] = -SIDE_WEIGHT / n
        return out
