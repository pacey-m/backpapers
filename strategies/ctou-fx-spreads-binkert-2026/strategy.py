"""Central-tendency reversion in G10 currency spreads.

Paper: Binkert, B., Itkin, D., Mangers Bastian, P. and Teichmann, J. (2026),
"Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity",
Mathematical Finance. doi:10.1111/mafi.70072 (arXiv:2512.24906)

Rules (meta.json "rules"):
1. Trade four spreads, each with leg 1 and leg 2: (AUD_USD, NZD_USD),
   (EUR_USD, GBP_USD), (USD_NOK, USD_SEK) and (EUR_USD, USD_CHF). Every step
   below is done separately for each spread, every session, using prices up to
   and including that session.
2. Take the last 500 sessions of both legs and divide each leg by its first
   price in that window, giving P1 and P2. Regress P1 on P2 by ordinary least
   squares with an intercept a0 to get the hedge ratio b. The spread is
   X = P1 - a0 - b*P2 over the window. The hedge ratio may be negative.
3. The central level Y is the exponentially weighted average of X over the
   window with a half-life of 60 sessions, computed recursively from the first
   value of the window (Y_first = X_first) and including the current session.
4. Estimate the reversion speed per session, k, by least squares without
   intercept of X_t - X_{t-1} on -(X_{t-1} - Y_{t-1}) over the window. Estimate
   the variance per session, v, as the mean squared residual of that regression.
5. The position in units of the spread per unit of capital is
   theta = -(k / v) * (X_today - Y_today). Leg 1 gets weight theta * P1_today and
   leg 2 gets weight -theta * b * P2_today. If k is zero or negative, or v is
   zero, both weights of that spread are zero.
6. Give each spread one quarter of the capital: multiply its two weights by
   0.25. Add the weights of the same currency pair across spreads (EUR_USD
   appears twice). If the sum of absolute weights exceeds 2, scale all weights by
   2 divided by that sum; otherwise leave them as they are.
7. Rebalance daily to the new target weights. There is no entry threshold,
   stop-loss or holding period.

Implementation notes
* Each leg's price is the pair's quoted price (QUOTE per BASE), including the
  USD_X pairs, which are not inverted.
* A spread needs 500 common non-missing sessions for both legs; otherwise it has
  zero weight. It also has zero weight if a regression denominator is zero.
* The EWMA uses alpha = 1 - 0.5**(1/60) without bias adjustment (adjust=False).
* The k regression uses the 499 one-session differences in the window.
* The signal uses spot prices only; carry is not part of it.
* The full weight vector is returned every session (never "no change").
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SPREADS = [
    ("AUD_USD", "NZD_USD"),
    ("EUR_USD", "GBP_USD"),
    ("USD_NOK", "USD_SEK"),
    ("EUR_USD", "USD_CHF"),
]
WINDOW = 500
HALF_LIFE = 60
SPREAD_SHARE = 0.25
MAX_GROSS = 2.0


def spread_weights(legs: pd.DataFrame) -> tuple[float, float]:
    """Unscaled (leg 1, leg 2) weights of one spread; legs has two price columns."""
    common = legs.dropna()
    if len(common) < WINDOW:
        return 0.0, 0.0
    window = common.iloc[-WINDOW:]
    p1 = window.iloc[:, 0].to_numpy(dtype=float) / float(window.iloc[0, 0])
    p2 = window.iloc[:, 1].to_numpy(dtype=float) / float(window.iloc[0, 1])

    dev2 = p2 - p2.mean()
    var2 = float(np.sum(dev2 ** 2))
    if var2 <= 0.0:
        return 0.0, 0.0
    b = float(np.sum(dev2 * (p1 - p1.mean()))) / var2
    a0 = float(p1.mean()) - b * float(p2.mean())

    x = p1 - a0 - b * p2
    y = pd.Series(x).ewm(halflife=HALF_LIFE, adjust=False).mean().to_numpy()

    gap = -(x[:-1] - y[:-1])
    change = np.diff(x)
    denom = float(np.sum(gap ** 2))
    if denom <= 0.0:
        return 0.0, 0.0
    k = float(np.sum(gap * change)) / denom
    v = float(np.mean((change - k * gap) ** 2))
    if k <= 0.0 or v <= 0.0:
        return 0.0, 0.0

    theta = -(k / v) * float(x[-1] - y[-1])
    w1 = theta * float(p1[-1])
    w2 = -theta * b * float(p2[-1])
    if not (math.isfinite(w1) and math.isfinite(w2)):
        return 0.0, 0.0
    return w1, w2


class Strategy(BaseStrategy):
    universe = [
        "AUD_USD",
        "NZD_USD",
        "EUR_USD",
        "GBP_USD",
        "USD_NOK",
        "USD_SEK",
        "USD_CHF",
    ]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        for leg1, leg2 in SPREADS:
            w1, w2 = spread_weights(prices[[leg1, leg2]])
            target[leg1] += SPREAD_SHARE * w1
            target[leg2] += SPREAD_SHARE * w2

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            target = {ticker: w * scale for ticker, w in target.items()}
        return target
