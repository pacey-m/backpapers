"""Momentum with a 10%/20% buy/hold spread.

Paper: Novy-Marx, R. and Velikov, M. (2016), "A Taxonomy of Anomalies and Their
Trading Costs", Review of Financial Studies 29(1), 104-147.
doi:10.1093/rfs/hhv063

Rules (meta.json "rules"):
1. Universe: on each decision date, take the S&P 500 members of that day that
   have the price history needed for the signal and a positive market value.
   The portfolio is long-short.
2. Signal, computed at each month-end t: each stock's cumulative return from the
   close of month-end t-12 to the close of month-end t-1, that is, eleven months
   that skip the most recent month. Use adjusted closes on the last session of
   each month.
3. Rank all eligible stocks on the signal and compute percentile breakpoints
   over this whole eligible set (our choice: S&P 500 breakpoints in place of
   NYSE breakpoints). The entry groups are the top and bottom 10%, and the
   holding groups are the top and bottom 20%.
4. Open a long position in every stock in the top 10% that is not already held
   long. Open a short position in every stock in the bottom 10% that is not
   already held short. At the first decision date, the portfolio consists of
   exactly these two groups.
5. Keep an existing long while the stock remains in the top 20%, and an existing
   short while it remains in the bottom 20%. Close a position once the stock
   falls outside that band. Also close it if the stock is no longer an eligible
   member (our choice).
6. Weighting: value-weight each side by current market value. Long weights are
   proportional to market value and sum to +1.0 of NAV. Short weights are
   proportional to market value and sum to -1.0 of NAV, for a gross exposure
   of 2.
7. Rebalance monthly on the last session of each month. Every held name is
   re-weighted to its current value weight, and trades execute at the next
   session's close.

Implementation notes
* Month-end closes are the rows of the last session of each calendar month in
  the window (a missing price there stays missing). The decision date's row is
  month-end t. The engine's one forced first decision is not a month-end; there
  the latest close stands in for it.
* A stock is eligible if it has prices at t-12, t-1 and t and a positive market
  value.
* A stock is in the top x% if its ascending rank divided by the number of
  eligible stocks is above 1 - x; the bottom groups mirror this. Ties are broken
  by ticker.
* Whether a name is held long or short is the sign of its current weight.
* Share classes: the market value given for each class is that of the whole
  company. Names on the same side with the same industry and the same latest
  annual filing (period end, filing day, assets, net income) are treated as one
  company, and its market value is split equally between them.
* Each side sums to 1 less a negligible margin, so that floating-point rounding
  cannot push gross exposure above 2.
* With fewer than 10 eligible stocks, or too little history, nothing is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
ENTRY_PERCENTILE = 0.90
HOLD_PERCENTILE = 0.80
SIDE_GROSS = 1.0 - 1e-9
MIN_NAMES = 10


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 290

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        if len(month_end) <= FORMATION_MONTHS:
            return {}

        start = month_end.iloc[-1 - FORMATION_MONTHS]
        end = month_end.iloc[-1 - SKIP_MONTHS]
        signal = end / start - 1.0
        cap = ctx.accounts.market_cap.reindex(prices.columns)
        eligible = np.isfinite(signal) & prices.iloc[-1].notna() & np.isfinite(cap) & (cap > 0.0)
        signal = signal[eligible].sort_index()

        count = len(signal)
        if count < MIN_NAMES:
            return {}

        rank = signal.rank(method="first")
        from_bottom = rank / count
        from_top = (count + 1 - rank) / count

        held = pd.Series(dict(ctx.holdings), dtype=float).reindex(signal.index).fillna(0.0)
        longs = (from_bottom > ENTRY_PERCENTILE) | ((held > 0.0) & (from_bottom > HOLD_PERCENTILE))
        shorts = (from_top > ENTRY_PERCENTILE) | ((held < 0.0) & (from_top > HOLD_PERCENTILE))

        target: dict[str, float] = {}
        for names, side in ((signal.index[longs], SIDE_GROSS), (signal.index[shorts], -SIDE_GROSS)):
            value = cap.reindex(names) / self._share_classes(ctx, names)
            weight = side * value / value.sum()
            target.update({ticker: float(w) for ticker, w in weight.items()})
        return target

    def _share_classes(self, ctx: Context, names: pd.Index) -> pd.Series:
        """Number of names in ``names`` belonging to the same company as each one."""
        accounts = ctx.accounts
        filing = pd.DataFrame({
            "industry": accounts.industry,
            "period_end": accounts.annual("period_end").loc[0],
            "filed": accounts.annual("filed").loc[0],
            "assets": accounts.annual("assets").loc[0],
            "net_income": accounts.annual("net_income").loc[0],
        }).reindex(names)
        known = filing.dropna(subset=["assets"])
        classes = pd.Series(1.0, index=names)
        if known.empty:
            return classes
        sizes = known.groupby(list(known.columns), dropna=False)["assets"].transform("size")
        classes.loc[sizes.index] = sizes.astype(float)
        return classes
