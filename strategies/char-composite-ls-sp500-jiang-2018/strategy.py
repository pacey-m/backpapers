"""Price-based firm characteristic composite long-short (S&P 500).

Paper: Jiang, F., Tang, G. and Zhou, G. (2018), "Firm Characteristics and
Chinese Stocks", Journal of Management Science and Engineering.
doi:10.3724/sp.j.1383.304014

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each month-end decision date; require at
   least 260 sessions of price history for a stock to be eligible.
2. For each eligible stock compute three characteristics from adjusted closes:
   (a) momentum = return from t-252 to t-21 sessions; (b) short-term reversal =
   minus the return over the last 21 sessions; (c) low volatility = minus the
   standard deviation of daily returns over the last 60 sessions.
3. Cross-sectionally standardise each characteristic (z-score, with
   winsorisation at +/-3), then take the equal-weighted average of the three
   z-scores as the composite score.
4. At the last session of each month, go long the top decile of composite
   score, equal weighted, with total long weight 1.0, and short the bottom
   decile, equal weighted, with total short weight -1.0 (gross exposure 2).
5. Hold until the next month-end rebalance; stocks that drop out of the index
   and have no price are dropped and the weights renormalised.

Implementation notes
* lookback = 260 sessions; a stock is eligible only if all 260 closes in the
  window are priced (no NaN), so every return used is defined.
* Momentum = close[t-21] / close[t-252] - 1 (rows -22 and -253); reversal =
  -(close[t] / close[t-21] - 1); volatility = sample std (ddof=1) of the last
  60 daily returns.
* Standardisation: z = (x - mean) / std across eligible stocks (ddof=1), then
  clipped to [-3, 3] (simplest reading of "winsorisation at +/-3"). A
  characteristic with zero cross-sectional dispersion gets z = 0.
* Decile size = max(1, floor(n / 10)) of the n stocks with a finite composite.
  Ties are broken by ticker (alphabetical) so the output is deterministic.
* Fewer than 50 eligible stocks: the portfolio is flat (empty dict).
* Rule 5: the engine sells stocks that leave the index at the next decision
  and closes delisted stocks at their last price. Weights are renormalised at
  the next month-end rebalance (no intra-month rebalancing), which is the
  simplest reading consistent with rule 5's "hold until the next rebalance".
* The engine's forced first decision is not a month-end; the same ranking is
  applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 260
MOM_START = 252
MOM_END = 21
REV_WINDOW = 21
VOL_WINDOW = 60
WINSOR = 3.0
MIN_STOCKS = 50
LONG_TOTAL = 1.0
SHORT_TOTAL = -1.0


def _zscore(x: pd.Series) -> pd.Series:
    sd = float(x.std())
    if not math.isfinite(sd) or sd <= 0.0:
        return pd.Series(0.0, index=x.index)
    return ((x - x.mean()) / sd).clip(-WINSOR, WINSOR)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        eligible = window.columns[window.notna().all()]
        px = window[eligible]
        if len(eligible) < MIN_STOCKS:
            return {}

        momentum = px.iloc[-1 - MOM_END] / px.iloc[-1 - MOM_START] - 1.0
        reversal = -(px.iloc[-1] / px.iloc[-1 - REV_WINDOW] - 1.0)
        rets = px.iloc[-VOL_WINDOW - 1:].pct_change().iloc[1:]
        low_vol = -rets.std()

        chars = pd.DataFrame({"mom": momentum, "rev": reversal, "vol": low_vol})
        chars = chars.replace([np.inf, -np.inf], np.nan).dropna()
        if len(chars) < MIN_STOCKS:
            return {}

        z = chars.apply(_zscore)
        score = z.mean(axis=1)
        score = score[np.isfinite(score)]
        n = len(score)
        if n < MIN_STOCKS:
            return {}

        k = max(1, n // 10)
        items = [(str(t), float(s)) for t, s in score.items()]
        top = [t for t, _ in sorted(items, key=lambda ts: (-ts[1], ts[0]))[:k]]
        bottom = [t for t, _ in sorted(items, key=lambda ts: (ts[1], ts[0]))[:k]]

        out: dict[str, float] = {}
        for t in top:
            out[t] = LONG_TOTAL / k
        for t in bottom:
            if t not in out:
                out[t] = SHORT_TOTAL / k
        return out
