"""Distance-method pairs trading on futures sectors.

Paper: Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006), "Pairs
Trading: Performance of a Relative-Value Arbitrage Rule", Review of Financial
Studies. doi:10.1093/rfs/hhj020

Rules (meta.json "rules"):
1. Sectors: equity indices (ES=F, NQ=F, YM=F); Treasuries (ZT=F, ZF=F, ZN=F,
   ZB=F); energy (CL=F, BZ=F, RB=F, HO=F); metals (GC=F, SI=F, HG=F, PL=F);
   grains and oilseeds (ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F).
2. Decisions are made at every daily close t. A formation date F is the last
   session of a calendar month. The active cohorts are those formed at the last
   sessions of the six calendar months before the month of t. Each cohort trades
   from the session after its F through the last session of the sixth calendar
   month after F.
3. Formation, for each cohort: take the 252 sessions ending on F. For each
   market, build a cumulative return index from daily returns (close divided by
   previous close, minus 1), equal to 1 on the first of those 252 sessions. A
   market is eligible only if it has price history covering the whole window.
4. Pair selection: within each sector, compute for every pair of eligible
   markets the sum of squared differences between their two indices over the
   formation window. Keep the pair with the smallest sum, giving at most five
   pairs per cohort. For each kept pair, sigma is the sample standard deviation
   of the daily index difference over the same window.
5. Trading signal: restart both indices of a pair at 1 on F. The spread is the
   first index minus the second, computed on each session after F up to t.
6. Go through the sessions after F in order, up to t. A closed pair opens when
   the absolute spread exceeds 2 sigma: short the market with the higher index
   and long the market with the lower index.
7. An open pair closes on the first later session at which the spread is zero or
   has the opposite sign to the spread at opening. After closing it may open
   again under the same rule, at the earliest on the following session.
8. A cohort's positions end when its trading period ends; it is then no longer
   among the six active cohorts.
9. Sizing: each open pair in each cohort has a weight of +1/30 of NAV in the long
   market and -1/30 in the short market (six cohorts times five pair slots).
   Closed or empty slots stay uninvested. Net the weights by market across all
   pairs and cohorts. Gross exposure is therefore at most 2.
10. Trade only when the set of open positions (cohort, pair, direction) differs
    from that at the previous session's close, including positions removed
    because a cohort expired. Then set every market to its net target weight.
    Otherwise return no change.

Implementation notes
* The strategy is stateless: each call rebuilds the active cohorts from the price
  history, once as of t and once as of t-1 (using the cohorts active in t-1's
  month). A cohort is identified by its formation date F.
* Missing closes are forward-filled. The cumulative return index is then the
  close divided by the close on the base session (the daily returns telescope).
  A market with no price at or before the first formation session is ineligible.
* A cohort with fewer than 252 sessions of history up to F contributes nothing;
  the 1/30 sizing does not change.
* Ties in pair selection go to the pair listed first in the sector order. The
  spread is first minus second in that order. If the closest pair has a sigma of
  0 or a non-finite sigma, that sector has no pair in that cohort.
* First decision: if nothing is held but pair positions are open, the target
  weights are set even though the set of positions is unchanged from t-1, so the
  portfolio starts invested.
* lookback = 420 sessions covers 252 formation sessions plus about seven months.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = (
    ("ES=F", "NQ=F", "YM=F"),
    ("ZT=F", "ZF=F", "ZN=F", "ZB=F"),
    ("CL=F", "BZ=F", "RB=F", "HO=F"),
    ("GC=F", "SI=F", "HG=F", "PL=F"),
    ("ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F"),
)
FORMATION_SESSIONS = 252
COHORTS = 6
ENTRY_SIGMAS = 2.0
PAIR_SLOTS = 30  # six cohorts times five pair slots


class Strategy(BaseStrategy):
    universe = [ticker for sector in SECTORS for ticker in sector]
    rebalance = "D"
    lookback = 420

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[self.universe].ffill().to_numpy(dtype=float)
        months = prices.index.to_period("M")
        last = len(prices) - 1

        current = self._open_positions(closes, months, prices.index, last)
        previous = self._open_positions(closes, months, prices.index, last - 1)
        if current == previous and (ctx.holdings or not current):
            return None

        units = {ticker: 0 for ticker in self.universe}
        for _, first, second, direction in current:
            units[first] += direction
            units[second] -= direction
        return {ticker: units[ticker] / PAIR_SLOTS for ticker in self.universe}

    def _open_positions(
        self,
        closes: np.ndarray,
        months: pd.PeriodIndex,
        dates: pd.DatetimeIndex,
        end: int,
    ) -> set[tuple[pd.Timestamp, str, str, int]]:
        """Open (F, first, second, direction of the first market) at row ``end``."""
        positions: set[tuple[pd.Timestamp, str, str, int]] = set()
        for months_back in range(1, COHORTS + 1):
            rows = np.flatnonzero(months == months[end] - months_back)
            if len(rows) == 0:
                continue
            formation = int(rows[-1])
            start = formation - FORMATION_SESSIONS + 1
            if start < 0:
                continue
            for first, second, sigma in self._select_pairs(closes[start:formation + 1]):
                a = self.universe.index(first)
                b = self.universe.index(second)
                after = closes[formation + 1:end + 1]
                spread = after[:, a] / closes[formation, a] - after[:, b] / closes[formation, b]
                direction = self._direction(spread, ENTRY_SIGMAS * sigma)
                if direction != 0:
                    positions.add((dates[formation], first, second, direction))
        return positions

    def _select_pairs(self, window: np.ndarray) -> list[tuple[str, str, float]]:
        """The closest pair of each sector over the formation window, with its sigma."""
        with np.errstate(divide="ignore", invalid="ignore"):
            index = window / window[0]
        eligible = np.isfinite(index).all(axis=0)

        pairs: list[tuple[str, str, float]] = []
        for sector in SECTORS:
            members = [t for t in sector if eligible[self.universe.index(t)]]
            best: tuple[str, str] | None = None
            best_ssd = np.inf
            best_sigma = 0.0
            for i, first in enumerate(members):
                for second in members[i + 1:]:
                    diff = index[:, self.universe.index(first)] - index[:, self.universe.index(second)]
                    ssd = float(np.sum(diff ** 2))
                    if ssd < best_ssd:
                        best = (first, second)
                        best_ssd = ssd
                        best_sigma = float(np.std(diff, ddof=1))
            if best is not None and np.isfinite(best_sigma) and best_sigma > 0.0:
                pairs.append((best[0], best[1], best_sigma))
        return pairs

    def _direction(self, spread: np.ndarray, entry: float) -> int:
        """State after the last session: +1 long first, -1 short first, 0 closed."""
        direction = 0
        for value in spread:
            if direction == 0:
                if value > entry:
                    direction = -1
                elif value < -entry:
                    direction = 1
            elif direction * value >= 0.0:
                # The spread is zero or has crossed to the other sign.
                direction = 0
        return direction
