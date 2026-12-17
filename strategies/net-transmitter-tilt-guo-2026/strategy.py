"""Country ETF net-transmitter tilt: long net receivers, short net transmitters.

Paper: Guo, C. and Feng, Y. (2026), "Quantile-frequency connectedness of equity
style factors across developed and emerging markets", Investment Analysts
Journal. doi:10.1080/10293523.2026.2760133

Rules (meta.json "rules"):
1. Universe: the 19 country ETFs listed in instruments (SPY included as the US leg).
2. At each month-end, take the last 250 sessions of daily simple returns for all ETFs.
3. For each pair (i, j), compute the correlation of r_i at t-1 with r_j at t
   over the window.
4. Net transmitter score of i = mean over j!=i of corr(r_i[t-1], r_j[t]) minus
   mean over j!=i of corr(r_j[t-1], r_i[t]).
5. Rank the ETFs by score. Go long the bottom 6 (net receivers) at +1/6 each,
   which totals +1.
6. Go short the top 6 (net transmitters) at -1/6 each, which totals -1.
7. All other ETFs get weight 0. Gross exposure is 2.
8. Hold until the next month-end, then recompute.

Implementation notes
* Returns are simple daily returns close-to-close. The window is the last 250
  returns (251 closes). The lagged series r_i[t-1] is taken inside the window, so
  each pair uses at most 249 aligned observations; NaNs are dropped pairwise.
* An ETF with fewer than 200 valid returns in the window is excluded for the
  month: it is neither ranked nor used as a counterpart j in others' scores.
  An ETF whose score is NaN (e.g. constant returns) is also excluded.
* The means over j!=i ignore NaN correlations.
* Ties are broken alphabetically by ticker (in both the long and short ranking).
* If fewer than 12 ETFs are eligible, the long and short legs cannot both have 6
  names, so the strategy holds nothing that month (simplest reading).
* The engine's forced first decision is not a month-end; there the latest
  window is used just the same.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
MIN_OBS = 200
N_SIDE = 6
LEG_WEIGHT = 1.0 / N_SIDE


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWJ", "EWG", "EWU", "EWC", "EWA", "EWQ", "EWL", "EWH", "EWS",
        "EWY", "EWT", "EWZ", "EWW", "INDA", "EZA", "FXI", "EWP", "EWI",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        window = prices.iloc[-(WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)

        eligible = sorted(t for t in self.universe
                          if t in rets.columns and int(rets[t].notna().sum()) >= MIN_OBS)
        if len(eligible) < 2 * N_SIDE:
            return out

        lagged = rets[eligible].shift(1)
        corr: dict[tuple[str, str], float] = {}
        for i in eligible:
            for j in eligible:
                if i != j:
                    corr[(i, j)] = float(lagged[i].corr(rets[j]))  # corr(r_i[t-1], r_j[t])

        scores: list[tuple[float, str]] = []
        for i in eligible:
            out_c = [corr[(i, j)] for j in eligible if j != i and math.isfinite(corr[(i, j)])]
            in_c = [corr[(j, i)] for j in eligible if j != i and math.isfinite(corr[(j, i)])]
            if not out_c or not in_c:
                continue
            score = float(np.mean(out_c)) - float(np.mean(in_c))
            if math.isfinite(score):
                scores.append((score, i))

        if len(scores) < 2 * N_SIDE:
            return out

        receivers = sorted(scores, key=lambda x: (x[0], x[1]))[:N_SIDE]
        transmitters = sorted(scores, key=lambda x: (-x[0], x[1]))[:N_SIDE]
        for _, t in receivers:
            out[t] = LEG_WEIGHT
        for _, t in transmitters:
            out[t] = -LEG_WEIGHT
        return out
