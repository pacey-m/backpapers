"""Short-horizon momentum across international stock markets.

Paper: Chan, K., Hameed, A. and Tong, W. H. S. (2000), "Profitability of
Momentum Strategies in the International Equity Markets", Journal of Financial
and Quantitative Analysis 35(2), 153-172. doi:10.2307/2676188

Rules (meta.json "rules"):
1. Universe: the 23 country ETFs listed in instruments. Decisions are made on
   the last session of each week.
2. Take each ETF's adjusted close on the last session of every week. The
   formation return at a week-end is that close divided by the close four
   week-ends earlier, minus 1.
3. At a given week-end, use the ETFs that have both closes. Subtract the
   equal-weighted average formation return of these ETFs from each ETF's
   formation return to get its relative return.
4. Build that week's cohort portfolio with weights proportional to the relative
   return: positive weights are scaled to sum to +1.0 and negative weights to
   sum to -1.0 (long 100% and short 100% of NAV). If all relative returns are
   zero, or fewer than 10 ETFs have data, the cohort is all zeros.
5. Holding period of four weeks with overlapping cohorts: the target weight of
   each ETF is the simple average of its weights in the four cohorts formed at
   the current week-end and the three preceding week-ends (each computed as
   above with its own four-week formation window).
6. Do not rescale after averaging, so gross exposure is at most 200% and is
   lower when cohorts disagree. Uninvested capital stays in cash.

Implementation notes
* A week is a calendar week (Monday to Sunday); its week-end close is the row of
  its last session in the window. Prices are not forward-filled.
* The decision date's close is the latest week-end close. The engine's one
  forced initial decision is not a week-end; there the latest close stands in
  for it.
* Four cohorts with four-week formation windows need 8 week-end closes; all
  weights are zero until the window holds that many.
* An ETF left out of a cohort counts as weight 0 in the four-cohort average.
* "All relative returns are zero" is tested with a small tolerance, so that
  floating-point noise is not scaled up into positions.
* lookback = 60 sessions (about 12 weeks) covers the 8 week-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_WEEKS = 4
COHORTS = 4
MIN_ETFS = 10
ZERO_TOL = 1e-12


def cohort_weights(end: pd.Series, start: pd.Series) -> pd.Series:
    """Relative-strength weights of one cohort (only ETFs with both closes)."""
    returns = (end / start - 1.0).dropna()
    if len(returns) < MIN_ETFS:
        return pd.Series(dtype=float)
    relative = returns - returns.mean()
    if float(relative.abs().max()) <= ZERO_TOL:
        return pd.Series(dtype=float)
    longs = relative.clip(lower=0.0)
    shorts = relative.clip(upper=0.0)
    return longs / longs.sum() + shorts / -shorts.sum()


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWO", "EWK", "EWC", "EDEN", "EWQ", "EWG",
        "EWH", "EIDO", "EWI", "EWJ", "EWY", "EWM", "EWN", "ENOR",
        "EZA", "EWP", "EWD", "EWL", "EWT", "THD", "EWU",
    ]
    rebalance = "W"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weeks = prices.index.to_period("W")
        week_end = prices.loc[~weeks.duplicated(keep="last")]
        if len(week_end) < FORMATION_WEEKS + COHORTS:
            return {t: 0.0 for t in self.universe}

        total = pd.Series(0.0, index=self.universe)
        for age in range(COHORTS):
            cohort = cohort_weights(
                week_end.iloc[-1 - age],
                week_end.iloc[-1 - age - FORMATION_WEEKS],
            )
            total = total + cohort.reindex(self.universe, fill_value=0.0)

        target = total / COHORTS
        return {t: float(target[t]) for t in self.universe}
