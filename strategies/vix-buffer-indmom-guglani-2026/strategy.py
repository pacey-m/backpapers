"""Industry momentum with a VIX-dependent switching buffer.

Paper: Guglani, D. (2026), "When Should an Equity Signal Pay to Trade?",
Zenodo (working paper). doi:10.5281/zenodo.25851601

Rules (meta.json "rules"):
1. Universe: nine industry ETFs, each standing for one Fama/French industry code:
   Enrgy = XLE, HiTec = XLK, Hlth = XLV, Manuf = XLI, NoDur = XLP, Other = XLF,
   Shops = RTH, Telcm = IYZ, Utils = XLU. The paper's tenth industry, consumer
   durables (Durbl), is left out. ^VIX is a signal only and always has weight 0.
2. Momentum score: with t the decision month-end, each ETF's score is
   P(t-1) / P(t-12) - 1, where P(t-k) is its adjusted close on the last session
   of the calendar month k months before the decision month. This covers eleven
   months and skips the latest one.
3. Ranking: rank the ETFs from 1 (highest score) to 9 (lowest). Ties are broken
   alphabetically by industry code: Enrgy, HiTec, Hlth, Manuf, NoDur, Other,
   Shops, Telcm, Utils.
4. Stress flag: let x be the ^VIX close of the equity session immediately before
   the month-end decision session. The threshold is the linearly interpolated
   75th percentile of the 252 ^VIX closes published before that session (x itself
   excluded). The month is a stress month only if x is strictly above the
   threshold. Never carry an older VIX value forward: if there is no ^VIX close
   on that exact session, treat the month as not stressed.
5. Selection: set the buffer b = 2 in a stress month and b = 0 otherwise. The
   first allocation takes the three top-ranked ETFs. Afterwards start from the
   three held, compare the best-ranked ETF not held with the worst-ranked ETF
   held, and swap them only if rank(held) - rank(outsider) > b. Repeat until this
   test fails; a difference equal to b keeps the holding. With b = 0 this gives
   the current top three.
6. Weights: each of the three selected ETFs gets one third of NAV, reset every
   month even if the selection does not change. Fully invested, long only, no
   leverage.
7. Timing: decide on the last NYSE session of each month and trade at the next
   session's close; old holdings earn that session's return, and positions then
   drift with prices until the next monthly rebalance.

Implementation notes
* The ETFs held are those in ctx.holdings. If three are not held (the start of
  the backtest), the top three are taken.
* x is the second to last row of the ^VIX column. The 252 closes of the threshold
  are the last 252 non-missing values before that row. With fewer than 252, the
  month is treated as not stressed.
* No positions are held unless all nine ETFs have both month-end prices.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end. It uses the same definitions relative to its calendar month.
* lookback = 300 sessions covers the month-end 12 months back and the 254 rows
  the stress flag needs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# In alphabetical order of industry code, which is the tie-break order.
ETFS = ["XLE", "XLK", "XLV", "XLI", "XLP", "XLF", "RTH", "IYZ", "XLU"]
VIX = "^VIX"
N_HOLD = 3
SKIP_MONTHS = 1
FORMATION_MONTHS = 12
VIX_WINDOW = 252
VIX_PERCENTILE = 75.0
STRESS_BUFFER = 2
CALM_BUFFER = 0


class Strategy(BaseStrategy):
    universe = ETFS + [VIX]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ranks = self._ranks(prices, ctx)
        if ranks is None:
            return {}
        buffer = STRESS_BUFFER if self._is_stressed(prices[VIX]) else CALM_BUFFER

        held = [t for t in ETFS if ctx.holdings.get(t, 0.0) != 0.0]
        if len(held) != N_HOLD:
            held = sorted(ETFS, key=ranks.get)[:N_HOLD]
        else:
            while True:
                outsider = min((t for t in ETFS if t not in held), key=ranks.get)
                worst = max(held, key=ranks.get)
                if ranks[worst] - ranks[outsider] <= buffer:
                    break
                held[held.index(worst)] = outsider

        return {t: 1.0 / N_HOLD for t in held}

    def _ranks(self, prices: pd.DataFrame, ctx: Context) -> dict[str, int] | None:
        """Momentum ranks (1 = highest score), or None if a month-end price is missing."""
        month_end = prices[ETFS].groupby(prices.index.to_period("M")).tail(1)
        month_end.index = month_end.index.to_period("M")
        month = ctx.date.to_period("M")
        recent, old = month - SKIP_MONTHS, month - FORMATION_MONTHS
        if recent not in month_end.index or old not in month_end.index:
            return None
        score = month_end.loc[recent] / month_end.loc[old] - 1.0
        if not np.isfinite(score.to_numpy(dtype=float)).all():
            return None
        # sorted() is stable, so ties keep the order of ETFS.
        ordered = sorted(ETFS, key=lambda t: -float(score[t]))
        return {t: i + 1 for i, t in enumerate(ordered)}

    def _is_stressed(self, vix: pd.Series) -> bool:
        """Whether the previous session's VIX is above the percentile of the closes before it."""
        if len(vix) < 2:
            return False
        latest = float(vix.iloc[-2])
        history = vix.iloc[:-2].dropna().to_numpy(dtype=float)[-VIX_WINDOW:]
        if not np.isfinite(latest) or len(history) < VIX_WINDOW:
            return False
        return bool(latest > np.percentile(history, VIX_PERCENTILE))
