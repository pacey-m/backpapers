"""Big-to-small lead-lag within sectors.

Paper: Hou, K. (2007), "Industry Information Diffusion and the Lead-lag Effect
in Stock Returns", Review of Financial Studies. doi:10.1093/revfin/hhm003

Rules (meta.json "rules"):
1. There are nine sector pairs (large-cap signal ETF, small-cap traded ETF):
   XLB and PSCM, XLE and PSCE, XLF and PSCF, XLI and PSCI, XLK and PSCT,
   XLP and PSCC, XLU and PSCU, XLV and PSCH, XLY and PSCD.
2. Decide on the last session of each week.
3. For each pair, compute the large-cap ETF's past-week return: its adjusted
   close on the decision date divided by its adjusted close on the last session
   of the previous calendar week, minus 1.
4. Rank the nine pairs by this large-cap return, from highest to lowest. Break
   ties by the order in which the pairs are listed above.
5. Go long the small-cap ETFs of the three highest-ranked pairs, each with
   weight +1/3 of NAV.
6. Go short the small-cap ETFs of the three lowest-ranked pairs, each with
   weight -1/3 of NAV.
7. The three middle pairs' small-cap ETFs and all nine large-cap ETFs have
   weight 0. Gross exposure is 200% and net exposure is zero.
8. Hold until the next weekly decision, when all weights are recomputed.

Implementation notes
* The previous week's last session is the latest row dated before the Monday of
  the decision date's week, so holiday-shortened weeks are handled.
* A pair is ranked only if both ETFs have a close on the decision date and the
  large-cap ETF has one on the previous week's last session. With fewer than
  six such pairs, all weights are 0.
* Python's sort is stable, so tied returns keep the listed pair order.
* The engine's one forced initial decision may not fall on a week's last
  session; the return then runs from the previous week's last close to that day.
* lookback = 15 sessions always reaches back into the previous week.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# (large-cap signal ETF, small-cap traded ETF), in tie-break order
PAIRS = [
    ("XLB", "PSCM"),
    ("XLE", "PSCE"),
    ("XLF", "PSCF"),
    ("XLI", "PSCI"),
    ("XLK", "PSCT"),
    ("XLP", "PSCC"),
    ("XLU", "PSCU"),
    ("XLV", "PSCH"),
    ("XLY", "PSCD"),
]
N_SIDE = 3
SIDE_WEIGHT = 1.0 / N_SIDE
MIN_PAIRS = 2 * N_SIDE


class Strategy(BaseStrategy):
    universe = [large for large, _ in PAIRS] + [small for _, small in PAIRS]
    rebalance = "W"
    lookback = 15

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        week_start = ctx.date.normalize() - pd.Timedelta(days=ctx.date.day_of_week)
        earlier = prices.loc[prices.index < week_start]
        if earlier.empty:
            return target
        previous = earlier.iloc[-1]
        current = prices.iloc[-1]

        ranked: list[tuple[float, str]] = []
        for large, small in PAIRS:
            now_large = float(current[large])
            then_large = float(previous[large])
            now_small = float(current[small])
            if not (math.isfinite(now_large) and math.isfinite(then_large) and math.isfinite(now_small)):
                continue
            ranked.append((now_large / then_large - 1.0, small))

        if len(ranked) < MIN_PAIRS:
            return target

        ranked.sort(key=lambda item: item[0], reverse=True)
        for _, small in ranked[:N_SIDE]:
            target[small] = SIDE_WEIGHT
        for _, small in ranked[-N_SIDE:]:
            target[small] = -SIDE_WEIGHT
        return target
