"""Commodity futures same-calendar-month seasonality.

Paper: Keloharju, M., Linnainmaa, J. T. and Nyberg, P. M. (2016), "Return
Seasonalities", The Journal of Finance 71(4), 1557-1590. doi:10.1111/jofi.12398

Rules (meta.json "rules"):
1. Universe: the 19 listed commodity futures. Decide at each month-end session
   (last session of month M); the position applies to the next calendar month.
2. For each future, and for each of the past N years (N up to 5, using as many
   as are available, minimum 3), compute the return of the target month (the
   month following the decision date) as the ratio of its last-session close to
   the previous month's last-session close minus 1, from the back-adjusted
   prices. Skip years where data is missing.
3. The signal is the simple average of these same-calendar-month returns over
   the available past years. Only use data before the decision date.
4. Rank the futures with a valid signal. Go long the top third and short the
   bottom third (rounded, at least 2 each side), equal weighted.
5. Weights: long leg sums to +0.5 and short leg to -0.5 (gross exposure 1.0).
   Others get 0.
6. Rebalance monthly at month-end, holding for the whole next month.

Implementation notes
* Month-end closes are the close of the last session of each calendar month in
  the window. For decision month P, the target month is P+1; the same-month
  return k years ago is close(end of P+1-12k) / close(end of P-12k) - 1, for
  k = 1..5. All of these closes are at least ~11 months before the decision.
* A year counts only if both month-end closes are in the window and finite.
* Data limit: the engine's warm-up data cannot fill more than about 750
  sessions before 2018, so lookback = 700 sessions (~2.8 years). That window
  holds at most 2 past same-month returns (k = 1, 2), so the rule's minimum of
  3 years could never be met and the strategy would never trade. As the
  extraction step allows, the minimum is relaxed to 2 years ("using as many as
  are available"); the code still uses up to 5 years if the window had them.
* "Rounded" uses round-half-up of n/3, then at least 2 per side. If fewer than
  4 futures have a valid signal, the strategy holds nothing.
* Ties are broken deterministically by ticker name.
* The engine's forced first decision is not a month-end; it is treated like one
  (its month is P, target month P+1).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_YEARS = 5
MIN_YEARS = 2  # relaxed from 3: the available history only fits 2 past years
MIN_PER_SIDE = 2
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}

        periods = prices.index.to_period("M")
        nxt = np.append(periods[1:].to_numpy(), None)
        is_last = np.array([periods[i] != nxt[i] for i in range(len(periods))])
        month_end = prices.loc[is_last].copy()
        month_end.index = periods[is_last]

        decision_month = pd.Timestamp(ctx.date).to_period("M")
        target = decision_month + 1

        signals: dict[str, float] = {}
        for t in self.universe:
            if t not in month_end.columns:
                continue
            col = month_end[t]
            rets = []
            for k in range(1, MAX_YEARS + 1):
                end_p = target - 12 * k
                start_p = decision_month - 12 * k
                if end_p not in col.index or start_p not in col.index:
                    continue
                p1 = float(col.loc[end_p])
                p0 = float(col.loc[start_p])
                if not (math.isfinite(p1) and math.isfinite(p0)) or p0 <= 0.0:
                    continue
                rets.append(p1 / p0 - 1.0)
            if len(rets) >= MIN_YEARS:
                signals[t] = float(np.mean(rets))

        n = len(signals)
        k = max(MIN_PER_SIDE, int(math.floor(n / 3.0 + 0.5)))
        if n < 2 * k:
            return out

        ranked = sorted(signals.items(), key=lambda kv: (-kv[1], kv[0]))
        longs = [t for t, _ in ranked[:k]]
        shorts = [t for t, _ in ranked[-k:]]
        for t in longs:
            out[t] = LEG_GROSS / k
        for t in shorts:
            out[t] = -LEG_GROSS / k
        return out
