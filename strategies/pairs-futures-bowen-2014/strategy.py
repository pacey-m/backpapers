"""Distance pairs trading across futures markets.

Paper: Bowen, D. A. and Hutchinson, M. C. (2014), "Pairs trading in the UK equity
market: risk and return", European Journal of Finance 22(14), 1363-1387.
doi:10.1080/1351847x.2014.953698

Rules (meta.json "rules"):
1. Universe: the 35 listed futures. For each market, build a price index from its
   daily closes (back-adjusted futures prices, so only ratios of prices are used).
2. A new pair portfolio is started at every month-end. Its formation period is the
   12 calendar months ending at that month-end, and it is then traded over the
   following 6 calendar months. Only markets with a complete price history over
   the formation period are eligible.
3. Within the formation period, divide each market's price by its price on the
   first session of the period, so every series starts at 1. For every possible
   pair, sum the squared daily differences between the two normalised series.
4. Keep the 5 distinct unordered pairs with the smallest sums of squared
   differences (a market may appear in more than one pair; counting each pair
   once is our choice). For each pair, record the standard deviation of the daily
   difference between its two normalised series over the formation period.
5. In the trading period, restart both normalised series at 1 at the formation
   month-end close (our choice). On each session from the first day of the
   trading period, open a pair that is not already open when the absolute
   difference between the two series is more than 2 formation-period standard
   deviations: go long the market with the lower normalised price and short the
   one with the higher.
6. Close an open pair on the first session where the two normalised series
   converge, meaning their difference reaches zero or changes sign relative to
   its sign at opening. A closed pair may open again later in the same trading
   period.
7. At the last session of the sixth trading month, close every pair of that
   portfolio still open, and open none on that day.
8. Committed capital: each of the 5 pairs has a fixed one-fifth of its
   portfolio's capital, with a long leg and a short leg each of that size.
   Capital of pairs that are not open stays in cash.
9. Six monthly portfolios are traded at the same time and averaged with equal
   weight, so each leg of each open pair is 1/30 of NAV (gross exposure at most
   2). Legs in the same market are netted across pairs and portfolios.
10. Signals are checked at every daily close and trades execute at the next
    session's close, matching the authors' one-day delay. New target weights are
    issued only on days when some pair opens or closes; otherwise positions are
    left unchanged.

Implementation notes
* No state is kept. On each call, the six portfolios formed at the month-ends of
  the six months before t's month are rebuilt from the price window and replayed
  day by day through t. A portfolio formed on t itself has no positions yet.
* "Opens or closes" means that some pair's state at t differs from its state at
  the previous session. A portfolio that expired at the previous month-end was
  already flat there, so the six live portfolios are enough for this comparison.
* A pair that closes on a session cannot reopen until a later session.
* The standard deviation is the sample standard deviation (ddof=1).
* Ties in the distance ranking are broken by the order of ``universe``.
* Isolated missing closes are forward-filled. A market also needs a positive
  price on the first and last formation sessions, which are the divisors.
* If nothing is held but the target is not empty (the engine's first decision),
  the full current target is returned even though no pair changed state.
* lookback = 420 sessions covers the 18 calendar months that are needed (six
  trading months and, before the oldest of them, a 12-month formation period).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
TRADING_MONTHS = 6
TOP_PAIRS = 5
ENTRY_SDS = 2.0
LEG_WEIGHT_DIVISOR = TOP_PAIRS * TRADING_MONTHS  # each leg is 1/30 of NAV


def select_pairs(formation: np.ndarray) -> list[tuple[int, int, float]]:
    """The closest pairs as (column a, column b, formation sd of their difference)."""
    eligible = np.flatnonzero(
        np.isfinite(formation).all(axis=0)
        & (formation[0] > 0.0)
        & (formation[-1] > 0.0)
    )
    if len(eligible) < 2:
        return []
    normalised = formation[:, eligible] / formation[0, eligible]
    first, second = np.triu_indices(len(eligible), k=1)
    spreads = normalised[:, first] - normalised[:, second]
    distance = (spreads ** 2).sum(axis=0)
    closest = np.argsort(distance, kind="stable")[:TOP_PAIRS]
    return [
        (int(eligible[first[p]]), int(eligible[second[p]]), float(spreads[:, p].std(ddof=1)))
        for p in closest
    ]


def replay(spread: np.ndarray, threshold: float) -> tuple[int, int]:
    """Pair state at the last two sessions: 0 = closed, else the spread's sign at opening."""
    previous = 0
    state = 0
    for gap in spread.tolist():
        previous = state
        if state != 0:
            if gap * state <= 0.0:
                state = 0
        elif abs(gap) > threshold:
            state = 1 if gap > 0.0 else -1
    return previous, state


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "D"
    lookback = 420

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        values = prices[self.universe].ffill().to_numpy(dtype=float)
        months = prices.index.year.to_numpy() * 12 + prices.index.month.to_numpy()
        current_month = int(months[-1])

        units = [0] * len(self.universe)
        changed = False
        for age in range(1, TRADING_MONTHS + 1):
            formation_month = current_month - age
            start = int(np.searchsorted(months, formation_month - FORMATION_MONTHS + 1, side="left"))
            end = int(np.searchsorted(months, formation_month, side="right"))
            # An earlier row must exist, so the formation period is known to be complete.
            if start == 0 or end <= start:
                continue
            expires_today = age == TRADING_MONTHS and ctx.is_month_end

            for a, b, sd in select_pairs(values[start:end]):
                base = end - 1  # formation month-end close
                spread = values[end:, a] / values[base, a] - values[end:, b] / values[base, b]
                previous, state = replay(spread, ENTRY_SDS * sd)
                if expires_today:
                    state = 0
                if state != previous:
                    changed = True
                # state +1: a is the higher series, so short a and long b.
                units[a] -= state
                units[b] += state

        target = {
            ticker: float(n) / LEG_WEIGHT_DIVISOR
            for ticker, n in zip(self.universe, units)
            if n != 0
        }
        if changed or (target and not ctx.holdings):
            return target
        return None
