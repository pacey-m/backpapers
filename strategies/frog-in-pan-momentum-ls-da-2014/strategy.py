"""Frog-in-the-Pan continuous-information momentum (long-short).

Paper: Da, Z., Gurun, U. G. and Warachka, M. (2014), "Frog in the Pan:
Continuous Information and Momentum", Review of Financial Studies 27(7),
2171-2218. doi:10.1093/rfs/hhu003

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point in time). Rebalance
   on the last session of each month.
2. Formation return R: cumulative return from the close 252 sessions before the
   decision date to the close 21 sessions before it (12-1 months, skipping the
   latest month). Drop stocks with missing prices in that window.
3. Information discreteness ID = sign(R) * (fraction of negative daily returns
   in the 231-session formation window minus the fraction of positive daily
   returns). Lower ID means more continuous information. A zero daily return
   counts as neither.
4. Rank stocks by R into quintiles. Winners = top quintile, losers = bottom
   quintile.
5. Within the winner quintile keep the third of stocks with the lowest ID (most
   continuous). Within the loser quintile also keep the third with the lowest ID.
6. Weights: equal weight long on the kept winners summing to +1.0, equal weight
   short on the kept losers summing to -1.0. Gross exposure is 2.
7. Hold until the next month-end, then recompute everything.

Implementation notes
* The decision date's close is prices.iloc[-1]; the close 252 sessions before it
  is prices.iloc[-253] and the close 21 sessions before it is prices.iloc[-22].
  The formation window is those 232 closes, giving 231 daily simple returns.
  Fractions of positive/negative returns are over those 231 returns.
* A stock qualifies only if all 232 closes in the formation window are priced
  and positive. Quintile sizes are computed on qualifying stocks: each extreme
  quintile holds floor(n / 5) stocks, and each kept third holds
  floor(quintile size / 3) stocks (at least 1).
* Ties (in R and in ID) are broken deterministically by ticker (alphabetical).
* If there are too few stocks to form a quintile, the portfolio is flat.
* The engine's forced first decision is not a month-end; the same computation
  is applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 252   # sessions before the decision date
SKIP = 21               # sessions skipped at the end (latest month)
N_QUANTILES = 5
KEEP_FRACTION_DIV = 3   # keep the lowest-ID third
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION_START + 1:
            return {}
        window = prices.iloc[-(FORMATION_START + 1):-SKIP]  # 232 closes
        ok = window.notna().all() & (window > 0).all()
        px = window.loc[:, ok]
        if px.shape[1] == 0:
            return {}

        rets = (px / px.shift(1) - 1.0).iloc[1:]  # 231 daily returns
        n_ret = len(rets)
        form_ret = px.iloc[-1] / px.iloc[0] - 1.0
        frac_pos = (rets > 0).sum() / n_ret
        frac_neg = (rets < 0).sum() / n_ret
        info_disc = np.sign(form_ret) * (frac_neg - frac_pos)

        df = pd.DataFrame({"R": form_ret, "ID": info_disc})
        df = df[np.isfinite(df["R"]) & np.isfinite(df["ID"])].sort_index()
        n = len(df)
        q_size = n // N_QUANTILES
        if q_size < 1:
            return {}
        keep = max(1, q_size // KEEP_FRACTION_DIV)

        by_r = df.sort_values("R", kind="mergesort")  # stable: ties by ticker
        losers = by_r.iloc[:q_size]
        winners = by_r.iloc[-q_size:]

        kept_w = winners.sort_index().sort_values("ID", kind="mergesort").index[:keep]
        kept_l = losers.sort_index().sort_values("ID", kind="mergesort").index[:keep]

        out: dict[str, float] = {}
        for t in kept_w:
            out[str(t)] = LEG_GROSS / len(kept_w)
        for t in kept_l:
            out[str(t)] = -LEG_GROSS / len(kept_l)
        return out
