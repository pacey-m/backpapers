"""Price-based anomaly composite long-short on S&P 500 members.

Paper: Li, Z., Liu, L. X., Liu, X. and Wei, K. C. J. (2023), "Replicating and
Digesting Anomalies in the Chinese A-Share Market", Management Science.
doi:10.1287/mnsc.2023.4904 (implemented from the abstract only; this tests a
proxy composite of three price-based signals in the S&P 500).

Rules (meta.json "rules"):
1. Decision date: last session of each month. Universe: the S&P 500 members on
   that date that have at least 100 sessions of adjusted closes.
2. For each stock compute: (a) R1 = total return over the last 21 sessions;
   (b) VOL = standard deviation of daily returns over the last 60 sessions;
   (c) MAX = maximum daily return over the last 21 sessions.
3. Cross-sectionally standardise (z-score) -R1, -VOL and -MAX, so that a high
   score means a low past return, low volatility and a low maximum daily
   return. Composite score = the simple average of the three z-scores.
4. Rank stocks by composite score. Long the top quintile and short the bottom
   quintile.
5. Within each leg, weights are equal. The long leg totals +1.0 and the short
   leg totals -1.0, so gross exposure is 2.0 and net exposure is about 0.
6. Hold until the next month-end rebalance. There is no stop, and no cash is
   held beyond the weights above.

Implementation notes
* "At least 100 sessions of adjusted closes" is read as: the last 100 closes in
  the window (ending at the decision date) are all priced. lookback = 120.
* Daily returns are simple returns from adjusted closes (no forward filling).
  R1 = close[t] / close[t-21] - 1. VOL uses the sample standard deviation.
* Stocks with a NaN or non-finite value in any signal are dropped before
  standardising. Each signal is z-scored across the remaining eligible stocks
  on the decision date (a signal with zero dispersion contributes 0).
* Quintile size = floor(N / 5) stocks per leg. Ties in the composite score are
  broken by ticker (alphabetical) for determinism. All other stocks get 0.
* The engine's forced first decision is not a month-end; the same rules are
  applied to it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_HISTORY = 100
R1_WINDOW = 21
VOL_WINDOW = 60
MAX_WINDOW = 21
QUANTILES = 5
LEG_GROSS = 1.0


def _zscore(x: pd.Series) -> pd.Series:
    sd = float(x.std())
    if not np.isfinite(sd) or sd <= 0.0:
        return pd.Series(0.0, index=x.index)
    return (x - x.mean()) / sd


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_HISTORY:
            return {}
        recent = prices.iloc[-MIN_HISTORY:]
        eligible = recent.columns[recent.notna().all(axis=0).to_numpy()]
        if len(eligible) == 0:
            return {}
        px = recent[eligible]
        rets = px / px.shift(1) - 1.0

        r1 = px.iloc[-1] / px.iloc[-1 - R1_WINDOW] - 1.0
        vol = rets.iloc[-VOL_WINDOW:].std()
        mx = rets.iloc[-MAX_WINDOW:].max()

        signals = pd.DataFrame({"r1": r1, "vol": vol, "max": mx})
        signals = signals.replace([np.inf, -np.inf], np.nan).dropna()
        n = len(signals) // QUANTILES
        if n == 0:
            return {}

        score = (
            _zscore(-signals["r1"]) + _zscore(-signals["vol"]) + _zscore(-signals["max"])
        ) / 3.0
        ranked = pd.DataFrame({"score": score, "ticker": score.index.astype(str)})
        ranked = ranked.sort_values(
            ["score", "ticker"], ascending=[False, True], kind="mergesort"
        )
        longs = list(ranked.index[:n])
        shorts = list(ranked.index[-n:])

        w = LEG_GROSS / n
        out: dict[str, float] = {str(t): float(w) for t in longs}
        for t in shorts:
            out[str(t)] = float(-w)
        return out
