"""Cross-Asset Regime Oscillator: banded S&P 500 exposure.

Paper: Brooks, R. (2026), "Does a Transparent Cross-Asset Regime Oscillator
Time the S&P 500? A Pre-Registered Test of a Public TradingView Indicator",
SSRN Working Paper. doi:10.2139/ssrn.7700598

Rules (meta.json "rules"):
1. Each session t, build five raw input series from adjusted daily closes,
   forward-filling any missing values of each series: (1) the credit ratio
   HYG/IEF; (2) the VIX level ^VIX; (3) the cyclical ratio XLI/XLU; (4) the
   yield slope ^TNX minus ^IRX, both quoted in percent; (5) the dollar index
   DX-Y.NYB.
2. For each series compute a z-score over the last 252 sessions including
   today: (today's value minus the 252-session mean) divided by the
   252-session standard deviation (sample standard deviation, ddof=1).
3. Orient each z-score so that a positive value means risk-on. Keep the sign
   for the credit ratio, the cyclical ratio and the yield slope. Flip the sign
   (multiply by -1) for VIX and for the dollar index.
4. Clamp each oriented z-score to the range [-2, +2].
5. Average the five clamped z-scores with equal weight. If a z-score is
   unavailable, average the available ones; if none is available, hold 0.
6. Map the average z to a score from 0 to 100: score = 50 + 25 * average z.
7. Assign the band and the SPY weight from the score: a score of 80 or more
   gives 100% SPY; 60 to below 80 gives 75%; 40 to below 60 gives 50%; 20 to
   below 40 gives 25%; below 20 gives 0%.
8. The rest of the capital is held as uninvested cash earning nothing. All
   signal tickers (HYG, IEF, XLI, XLU, ^VIX, ^TNX, ^IRX, DX-Y.NYB) always have
   weight 0.
9. Rebalance every session. Return 'no change' when the band, and hence the
   target SPY weight, is the same as the current one, so trades happen only on
   band changes.

Implementation notes
* A z-score is available only with a full window of 252 non-missing values
  (after forward-filling) and a finite, non-zero standard deviation.
* The "current" target is found without state: if SPY is not held it is 0;
  if SPY is held it is the target computed from the previous session's window
  (prices without the last row), because that decision's trade has executed
  by the close of t. Holdings drift between band changes, so the held weight
  itself is not compared with the target.
* Band thresholds use >= on each lower bound.
* lookback = 260 sessions: 252 for today's window plus one for the previous
  session's window, with a small buffer.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
CLAMP = 2.0
BANDS = [(80.0, 1.0), (60.0, 0.75), (40.0, 0.50), (20.0, 0.25)]


def _zscore(series: pd.Series) -> float | None:
    window = series.iloc[-WINDOW:]
    if len(window) < WINDOW or window.isna().any():
        return None
    std = float(window.std(ddof=1))
    if not math.isfinite(std) or std <= 0.0:
        return None
    z = (float(window.iloc[-1]) - float(window.mean())) / std
    return z if math.isfinite(z) else None


def _target(px: pd.DataFrame) -> float:
    series = [
        (px["HYG"] / px["IEF"], 1.0),
        (px["^VIX"], -1.0),
        (px["XLI"] / px["XLU"], 1.0),
        (px["^TNX"] - px["^IRX"], 1.0),
        (px["DX-Y.NYB"], -1.0),
    ]
    zs = []
    for s, sign in series:
        z = _zscore(s)
        if z is not None:
            zs.append(max(-CLAMP, min(CLAMP, sign * z)))
    if not zs:
        return 0.0
    score = 50.0 + 25.0 * (sum(zs) / len(zs))
    for lower, weight in BANDS:
        if score >= lower:
            return weight
    return 0.0


class Strategy(BaseStrategy):
    universe = ["SPY", "HYG", "IEF", "XLI", "XLU", "^VIX", "^TNX", "^IRX", "DX-Y.NYB"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices.ffill()
        target = _target(px)
        if ctx.holdings.get("SPY", 0.0) == 0.0:
            current = 0.0
        else:
            current = _target(px.iloc[:-1])
        if target == current:
            return None
        return {"SPY": float(target)}
