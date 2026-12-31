"""Weekly low-volatility 20-stock S&P 500 sleeve.

Paper: Helm, C. (2026), "Three Pre-Registered Bets: A One-Shot Out-of-Sample
Test of Retail Strategy Candidates", Figshare. doi:10.6084/m9.figshare.34781529

Rules (meta.json "rules"):
1. Decide on the last session of each week; trades execute at the next
   session's close.
2. Eligible stocks are the S&P 500 members on the decision date that have a
   price on that date and at least 252 daily returns of history (253 closes).
3. Data-quality filter: count the days on which a stock's daily return exceeded
   30% in absolute value and the next day's return (our choice of 'followed
   by') was more than 20% in the opposite direction. Use only prices up to the
   decision date, over the history available (our choice). Drop the stock if
   there are three or more such days.
4. For each eligible stock compute the standard deviation of its last 252 daily
   close-to-close returns. A stock for which this cannot be computed is dropped
   for that week. Lower is better.
5. Rank the scored stocks from lowest to highest volatility, breaking ties by
   ticker in ascending order. The best stock has zero-based rank 0.
6. Hysteresis: a currently held stock stays if it is still scored and its
   zero-based rank is below 0.2 times the number of scored stocks. All other
   holdings are sold. Then add the best-ranked stocks not already held until 20
   names are held. On the first decision, take the 20 best-ranked.
7. Give each held stock an equal weight of 1 divided by the number held
   (normally 5%), long only, with 100% of NAV invested.
8. No-trade band: the paper skips resizing of continuing positions when the
   weight gap is at most 2 percentage points, while entries and exits always
   trade. We approximate this (our choice): if the set of held stocks is
   unchanged, return 'no change'; if it changes, set all holdings to equal
   weight.

Implementation notes
* "History available" for the data-quality filter is the price window passed to
  the strategy. lookback = 500 sessions, about the longest the index data allows.
* A daily return needs a close on both days (no forward-filling), and a stock
  needs all of its last 252 returns to be valid.
* The standard deviation is the sample standard deviation.
* "Currently held" means the stocks in ctx.holdings.
* If fewer than 20 stocks are scored, all of them are held in equal weight.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_HOLD = 20
VOL_WINDOW = 252
JUMP = 0.30
REVERSAL = 0.20
MAX_SPIKES = 3          # this many spike-and-reversal days drops the stock
KEEP_DIVISOR = 5        # keep while rank < n_scored / 5 (the calmest 0.2)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        returns = prices / prices.shift(1) - 1.0

        following = returns.shift(-1)
        spikes = ((returns > JUMP) & (following < -REVERSAL)) | (
            (returns < -JUMP) & (following > REVERSAL)
        )
        clean = spikes.sum() < MAX_SPIKES

        recent = returns.iloc[-VOL_WINDOW:]
        eligible = prices.iloc[-1].notna() & (recent.count() == VOL_WINDOW) & clean

        vol = recent.loc[:, eligible].std().sort_index()
        vol = vol[np.isfinite(vol)].sort_values(kind="mergesort")
        ranked = list(vol.index)

        held = set(ctx.holdings)
        cutoff = len(ranked) / KEEP_DIVISOR
        kept = [t for rank, t in enumerate(ranked) if t in held and rank < cutoff]
        additions = [t for t in ranked if t not in kept]
        selected = kept + additions[: max(N_HOLD - len(kept), 0)]

        if set(selected) == held:
            return None
        if not selected:
            return {}
        weight = 1.0 / len(selected)
        return {t: weight for t in selected}
