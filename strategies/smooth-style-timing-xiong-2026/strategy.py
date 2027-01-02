"""Smooth macro score timing of growth/tech vs defensive income ETFs.

Paper: Xiong, Z. (2026), "Continuous Timing Signals for Growth-Defensive Style
Allocation: Factor Attribution, Risk Matching, and Out-of-Sample Evidence".
arXiv:2605.20636

Rules (meta.json "rules"):
1. Universe and timing: basket G is the equal-weight average of QQQ, XLK, VGT,
   SPYG and VUG, and basket D is the equal-weight average of SCHD, VYM, VTV,
   FDVV and COWZ. The signal is computed after each session's close and the
   target is traded daily.
2. Basket returns: each basket's daily return is the simple mean of its five
   members' daily close-to-close returns. A missing price is forward-filled for
   at most three sessions before returns are computed; longer gaps and
   pre-listing periods are not filled. The series R_G - R_D starts on the first
   session from 2016-12-21 on which all ten ETFs have a return, and no earlier
   partial-basket returns are used anywhere. If a member lacks a return after
   that start, the basket averages the others.
3. Standardisation: z(x) is an expanding z-score, (x_t minus the mean of all
   values of x up to t) divided by their standard deviation, using all available
   values of x. At least 20 observations are required before it is defined.
4. Inputs: r = -z(TNX_t - TNX_{t-21}); d = -z(SPY drawdown), where drawdown is
   SPY close divided by its highest close since the data start, minus 1;
   vh = z(P), where P is the percentile rank of today's VIX close within the
   last 756 sessions including today; vr = -z(VIX_t - VIX_{t-21});
   g = z(the 126-session compounded return of the daily series R_G - R_D),
   defined only once 126 daily values of that series exist.
5. Smooth components, with softplus(x) = ln(1 + e^x): HighVIX = softplus(vh),
   VIXRelief = softplus(vr), LowVIX = softplus(-vh), GrowthExt = softplus(g),
   RateQuiet = exp(-0.5 r^2). Interactions: i1 = r * vh,
   i2 = HighVIX * VIXRelief, i3 = GrowthExt * LowVIX,
   i4 = GrowthExt * LowVIX * RateQuiet.
6. Score: Core = 0.5 r + 0.5 d; Stress = 0.5 z(i1) + 0.5 z(i2);
   Crowded = 0.5 z(i3) + 0.5 z(i4);
   Raw = Core + 0.50 * Stress - 0.05 * Crowded; S = z(Raw).
7. Weights: the target G weight is 0.5 + 0.5 * tanh(S / 0.75). The held G weight
   is smoothed as w_t = 0.95 * w_{t-1} + 0.05 * target_t, starting from w = 0.5
   before the first defined score.
8. Positions: each G ETF gets w_t / 5 and each D ETF gets (1 - w_t) / 5. SPY,
   ^VIX and ^TNX always have weight 0. Before the score is first defined, hold
   cash.

Implementation notes
* Every series and the smoothed weight are recomputed from the start of the
  history on each call (expanding = True), so no state is stored.
* "Data start" is the first row the engine provides: the first session on which
  every instrument is priced (about December 2016, when COWZ listed). Earlier
  SPY, VIX and TNX history is not available, so the expanding z-scores and the
  SPY peak begin there, and the first score comes in about early 2020.
* lookback = 813: 756 closes for the first VIX percentile, then three stacked
  20-observation z-scores (vh, the interactions, Raw), each adding 19 rows.
* ^VIX and ^TNX are forward-filled. The 21-session changes are differences in
  levels. Standard deviations use ddof = 1; a zero one leaves z undefined.
* P is the share of the last 756 closes that are <= today's close.
* If the score is undefined on a later date, the smoothed weight is carried.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROWTH = ["QQQ", "XLK", "VGT", "SPYG", "VUG"]
DEFENSIVE = ["SCHD", "VYM", "VTV", "FDVV", "COWZ"]
SPREAD_START = pd.Timestamp("2016-12-21")
FILL_LIMIT = 3
MIN_OBS = 20
CHANGE_DAYS = 21
VIX_WINDOW = 756
GROWTH_WINDOW = 126
STRESS_WEIGHT = 0.50
CROWDED_WEIGHT = 0.05
TAU = 0.75
ETA = 0.05
START_WEIGHT = 0.5


def _zscore(x: pd.Series) -> pd.Series:
    """Expanding z-score over all non-missing values up to each date."""
    history = x.expanding(min_periods=MIN_OBS)
    std = history.std()
    return (x - history.mean()) / std.where(std > 0.0)


def _softplus(x: pd.Series) -> pd.Series:
    return np.logaddexp(0.0, x)


class Strategy(BaseStrategy):
    universe = GROWTH + DEFENSIVE + ["SPY", "^VIX", "^TNX"]
    rebalance = "D"
    expanding = True
    lookback = VIX_WINDOW + 3 * (MIN_OBS - 1)

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        score = self._score(prices).dropna()
        if score.empty:
            return {}

        targets = 0.5 + 0.5 * np.tanh(score.to_numpy() / TAU)
        path = pd.Series(np.concatenate(([START_WEIGHT], targets)))
        growth_weight = float(path.ewm(alpha=ETA, adjust=False).mean().iloc[-1])

        out = {t: growth_weight / len(GROWTH) for t in GROWTH}
        out.update({t: (1.0 - growth_weight) / len(DEFENSIVE) for t in DEFENSIVE})
        return out

    def _score(self, prices: pd.DataFrame) -> pd.Series:
        """The score S for every session in ``prices`` (NaN while undefined)."""
        etfs = prices[GROWTH + DEFENSIVE].ffill(limit=FILL_LIMIT)
        returns = etfs / etfs.shift(1) - 1.0
        complete = returns.notna().all(axis=1) & (returns.index >= SPREAD_START)
        if not complete.any():
            return pd.Series(np.nan, index=prices.index)
        first = complete.index[complete.to_numpy()][0]
        spread = returns[GROWTH].mean(axis=1) - returns[DEFENSIVE].mean(axis=1)
        spread = spread.where(spread.index >= first)

        tnx = prices["^TNX"].ffill()
        vix = prices["^VIX"].ffill()
        spy = prices["SPY"]

        r = -_zscore(tnx - tnx.shift(CHANGE_DAYS))
        d = -_zscore(spy / spy.cummax() - 1.0)
        percentile = vix.rolling(VIX_WINDOW).rank(method="max", pct=True)
        vh = _zscore(percentile)
        vr = -_zscore(vix - vix.shift(CHANGE_DAYS))
        compounded = np.expm1(np.log1p(spread).rolling(GROWTH_WINDOW).sum())
        g = _zscore(compounded)

        high_vix = _softplus(vh)
        vix_relief = _softplus(vr)
        low_vix = _softplus(-vh)
        growth_ext = _softplus(g)
        rate_quiet = np.exp(-0.5 * r ** 2)

        i1 = r * vh
        i2 = high_vix * vix_relief
        i3 = growth_ext * low_vix
        i4 = growth_ext * low_vix * rate_quiet

        core = 0.5 * r + 0.5 * d
        stress = 0.5 * _zscore(i1) + 0.5 * _zscore(i2)
        crowded = 0.5 * _zscore(i3) + 0.5 * _zscore(i4)
        raw = core + STRESS_WEIGHT * stress - CROWDED_WEIGHT * crowded
        return _zscore(raw)
