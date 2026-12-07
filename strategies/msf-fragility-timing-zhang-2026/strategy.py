"""Market-Side Fragility (MSF) index equity timing.

Paper: Zhang, B., Qi, C., Chen, Y. and Wang, Y. (2026), "The Critical Edge of
the AI Compute Network: Token Deflation, Circular Financing, and a Daopological
Early-Warning Index", Zenodo. doi:10.5281/zenodo.24304069

Rules (meta.json "rules"):
1. Compute the following on every month-end decision date, using daily closes
   up to and including that date.
2. Component 1, volatility: the ^VIX close. Higher means more fragile.
3. Component 2, equity drawdown: SPY close divided by its maximum close over
   the last 252 sessions, minus 1. A more negative value means more fragile,
   so use its negative.
4. Component 3, credit stress: the 63-session log change of the ratio HYG/IEF.
   Use its negative, so that underperformance of high yield versus Treasuries
   (spread widening) means more fragile.
5. Component 4, term spread: ^TNX close minus ^IRX close (10-year minus
   3-month yield, in percentage points). Lower or inverted means more fragile,
   so use its negative.
6. Build a daily history of each component (each sign-adjusted so that higher
   means more fragile). On the decision date, compute the percentile rank of
   today's value within that component's trailing 504 sessions, including
   today, as a number in [0, 1].
7. MSF = 100 x the equal-weighted average of the four percentile ranks.
8. If MSF is 70 or higher, set SPY weight to 0 and hold cash. Otherwise hold
   SPY at weight 1.0.
9. There is no hysteresis: the state is re-evaluated at every month-end.
   Weights for ^VIX, ^TNX, ^IRX, HYG and IEF are always 0.

Implementation notes
* Series are already aligned on the NYSE session index; any missing index
  values (e.g. ^IRX/^TNX holidays) are forward-filled on a copy.
* Percentile rank = (number of valid values in the trailing 504-session window
  that are <= today's value) / (number of valid values in that window).
* lookback = 754 sessions, the most the data allows (warm-up data starts at
  2015-01-02). The drawdown uses a full 252-session rolling maximum, so its
  first value needs 252 rows and its trailing 504-session window holds 503
  valid values; per the extraction notes, all available values are then used.
  The other three components have a full 504 values.
* Fallbacks (from the extraction notes): if a component has fewer than 504
  valid values in the window, all available values are used; a component with
  fewer than 252 valid values, or NaN today, is left out and the remaining
  components are averaged. If no component is usable, hold SPY at 1.0.
* The engine's forced first decision is not a month-end; the latest close is
  used there like on any decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DD_WINDOW = 252
CREDIT_WINDOW = 63
RANK_WINDOW = 504
MIN_VALID = 252
THRESHOLD = 70.0


def _percentile_today(series: pd.Series) -> float:
    """Share of the trailing window (valid values, today included) <= today's value."""
    window = series.iloc[-RANK_WINDOW:]
    today = window.iloc[-1]
    valid = window.dropna()
    if pd.isna(today) or len(valid) < MIN_VALID:
        return float("nan")
    return float((valid <= today).sum()) / float(len(valid))


class Strategy(BaseStrategy):
    universe = ["SPY", "HYG", "IEF", "^VIX", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 754

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices.ffill()
        spy = px["SPY"]
        components = [
            px["^VIX"],
            -(spy / spy.rolling(DD_WINDOW, min_periods=DD_WINDOW).max() - 1.0),
            -np.log(px["HYG"] / px["IEF"]).diff(CREDIT_WINDOW),
            -(px["^TNX"] - px["^IRX"]),
        ]
        ranks = [_percentile_today(c.replace([np.inf, -np.inf], np.nan)) for c in components]
        valid = [r for r in ranks if not np.isnan(r)]

        spy_weight = 1.0
        if valid:
            msf = 100.0 * sum(valid) / len(valid)
            if msf >= THRESHOLD:
                spy_weight = 0.0

        out = {t: 0.0 for t in self.universe}
        out["SPY"] = float(spy_weight)
        return out
