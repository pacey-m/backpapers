"""Net stock issuance long-short with a 10%/20% buy/hold spread.

Paper: Novy-Marx, R. and Velikov, M. (2016), "A Taxonomy of Anomalies and Their
Trading Costs", Review of Financial Studies. doi:10.1093/rfs/hhv063

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, take the S&P 500 members on that
   date that have a price, a market value and the share data needed for the
   signal.
2. Signal: net issuance is the year-over-year change in split-adjusted shares
   outstanding. Take the `shares` item of the latest fiscal quarter filed before
   the decision date and divide it by `shares` of the quarter ending about one
   year earlier (period end 320 to 410 days before the latest one, closest to
   365), after the split adjustment, and subtract 1.
3. Split adjustment: go through the consecutive quarterly share counts between
   the two quarters. If a step's ratio (later/earlier) is within 3% of a standard
   split factor k (1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50, or the
   reciprocal of any of 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50), divide that
   step's ratio by k. The product of the adjusted step ratios is the
   year-over-year ratio. If it is above 50 or below 1/50, treat the signal as
   missing (data error).
4. Timing: use the most recent quarter the company had filed by the decision
   date, and update every month. The signal is missing if either quarter's share
   count is absent or not positive, or if the latest period end is more than 200
   days before the decision date.
5. Breakpoints: compute the 10th, 20th, 80th and 90th percentiles of net
   issuance across all eligible members on the date.
6. Buy/hold rule: open a long in a stock when its net issuance is at or below the
   10th percentile, and keep an existing long while it stays at or below the 20th
   percentile. Open a short when it is at or above the 90th percentile, and keep
   an existing short while it stays at or above the 80th percentile. Close any
   position that fails its hold condition, loses its signal or leaves the index.
7. Weighting: value-weight by current market value within each side. Long weights
   sum to +1.0 of NAV and short weights to -1.0 (gross 2.0), reset at every
   month-end. If one side has no stocks, that side is left empty.
8. Rebalance monthly: decide on the last session of each month and trade at the
   next session's close.

Implementation notes
* Quarters are ordered by period end. Annual period-end share counts are merged
  into the quarterly series (a fiscal fourth quarter may appear only there),
  without duplicate period ends; a valid quarterly count takes precedence.
* The year-earlier quarter is chosen by period end; if its count is absent or not
  positive the signal is missing. Missing intermediate counts are skipped, so the
  step ratio is taken between adjacent available counts.
* If several split factors match a step, the nearest one is used.
* Percentiles use numpy's default linear interpolation.
* A held long that meets the short entry condition is shorted, and the reverse.
  A stock meeting both entry conditions (only possible with massive ties) is not
  held.
* market_cap is the whole company for each share class, as the data provides it.
* Each side is scaled to 1 - 1e-9 so rounding cannot push gross above 2.0.
* The engine's forced first decision has no positions, so only the entry
  thresholds apply there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_GAP_DAYS = 320
MAX_GAP_DAYS = 410
TARGET_GAP_DAYS = 365
MAX_STALE_DAYS = 200
SPLIT_TOLERANCE = 0.03
MAX_RATIO = 50.0
WHOLE_FACTORS = [2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50]
SPLIT_FACTORS = np.array([1.5] + [float(k) for k in WHOLE_FACTORS] + [1.0 / k for k in WHOLE_FACTORS])
LONG_ENTRY, LONG_HOLD, SHORT_HOLD, SHORT_ENTRY = 10.0, 20.0, 80.0, 90.0
SIDE_GROSS = 1.0 - 1e-9


def _is_count(value: float) -> bool:
    return math.isfinite(value) and value > 0.0


def _net_issuance(days: np.ndarray, shares: np.ndarray, decision_day: int) -> float:
    """Split-adjusted year-over-year change in shares; NaN if missing.

    ``days`` are period ends (day numbers) with quarterly records listed first.
    """
    counts: dict[int, float] = {}
    for day, value in zip(days.tolist(), shares.tolist()):
        if day not in counts or not _is_count(counts[day]):
            counts[day] = value
    if not counts:
        return math.nan

    latest = max(counts)
    if decision_day - latest > MAX_STALE_DAYS or not _is_count(counts[latest]):
        return math.nan
    prior = [d for d in counts if MIN_GAP_DAYS <= latest - d <= MAX_GAP_DAYS]
    if not prior:
        return math.nan
    start = min(prior, key=lambda d: (abs(latest - d - TARGET_GAP_DAYS), latest - d))
    if not _is_count(counts[start]):
        return math.nan

    chain = np.array([counts[d] for d in sorted(counts) if start <= d <= latest and _is_count(counts[d])])
    steps = chain[1:] / chain[:-1]
    errors = np.abs(steps[:, None] / SPLIT_FACTORS - 1.0)
    nearest = errors.argmin(axis=1)
    is_split = errors.min(axis=1) <= SPLIT_TOLERANCE
    ratio = float(np.prod(np.where(is_split, steps / SPLIT_FACTORS[nearest], steps)))
    if ratio > MAX_RATIO or ratio < 1.0 / MAX_RATIO:
        return math.nan
    return ratio - 1.0


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        tickers = list(accounts.tickers)

        # Quarterly records first, then annual ones, stacked by row.
        ends = np.concatenate([accounts.quarterly("period_end").to_numpy(),
                               accounts.annual("period_end").to_numpy()]).astype("datetime64[D]")
        shares = np.concatenate([accounts.quarterly("shares").to_numpy(dtype=float),
                                 accounts.annual("shares").to_numpy(dtype=float)])
        known = ~np.isnat(ends)
        days = ends.astype("int64")
        decision_day = int(ctx.date.to_datetime64().astype("datetime64[D]").astype("int64"))

        signal = pd.Series(
            [_net_issuance(days[known[:, j], j], shares[known[:, j], j], decision_day)
             for j in range(len(tickers))],
            index=tickers, dtype=float)

        price = prices.iloc[-1].reindex(tickers)
        cap = accounts.market_cap.reindex(tickers).astype(float)
        eligible = signal.notna() & price.notna() & np.isfinite(cap) & (cap > 0.0)
        signal = signal[eligible]
        cap = cap[eligible]
        if signal.empty:
            return {}

        p10, p20, p80, p90 = np.percentile(
            signal.to_numpy(), [LONG_ENTRY, LONG_HOLD, SHORT_HOLD, SHORT_ENTRY])

        held = pd.Series([ctx.holdings.get(t, 0.0) for t in signal.index], index=signal.index, dtype=float)
        enter_long = signal <= p10
        enter_short = signal >= p90
        keep_long = (held > 0.0) & (signal <= p20) & ~enter_short
        keep_short = (held < 0.0) & (signal >= p80) & ~enter_long
        longs = (enter_long | keep_long) & ~(enter_long & enter_short)
        shorts = (enter_short | keep_short) & ~(enter_long & enter_short)

        result: dict[str, float] = {}
        for side, sign in ((longs, 1.0), (shorts, -1.0)):
            side_cap = cap[side]
            if side_cap.empty:
                continue
            side_weights = side_cap / side_cap.sum() * SIDE_GROSS
            for ticker, weight in side_weights.items():
                result[ticker] = sign * float(weight)
        return result
