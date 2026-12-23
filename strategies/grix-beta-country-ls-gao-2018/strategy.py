"""Tail-risk-concern beta sort on country ETFs (VIX proxy).

Paper: Gao, G. P., Lu, X. and Song, Z. (2018), "Tail Risk Concerns Everywhere",
Management Science. doi:10.1287/mnsc.2017.2949

Rules (meta.json "rules"):
1. At each month-end, compute daily log changes of ^VIX and daily returns of
   each country ETF over the last 252 sessions.
2. For each ETF, estimate the beta from a univariate OLS regression of its daily
   return on the same-day VIX log change.
3. Rank the ETFs by beta. Betas are mostly negative, so the most negative beta
   means the most tail-exposed.
4. Go long the 5 ETFs with the most negative betas at +0.2 each (total +1.0).
5. Go short the 5 ETFs with the highest (least negative) betas at -0.2 each
   (total -1.0).
6. Other ETFs and ^VIX get weight 0. Hold until the next month-end; there is no
   cash yield on the residual.

Implementation notes
* The window is the last 253 closes (252 daily changes ending at the decision
  date). ETF returns are simple returns, VIX changes are log changes, on the
  same dates.
* OLS slope with intercept: beta = cov(r, dlnVIX) / var(dlnVIX).
* An ETF with any missing price in the window is skipped. If fewer than 10 ETFs
  have a valid beta (or VIX has no variance / is missing), the portfolio is held
  in cash (all weights 0).
* Ties in beta are broken by ticker so the ranking is deterministic.
* ^VIX is a signal only; its weight is always 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
ETFS = ["EWJ", "EWG", "EWU", "EWQ", "EWC", "EWA", "EWH", "EWS",
        "EWY", "EWT", "EWZ", "EWW", "EWP", "EWI", "EWL", "EWD"]
WINDOW = 252
N_SIDE = 5
LEG_WEIGHT = 0.2
MIN_VALID = 10


class Strategy(BaseStrategy):
    universe = ETFS + [VIX]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        window = prices.iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1:
            return out

        vix = window[VIX]
        if vix.isna().any() or (vix <= 0).any():
            return out
        dvix = np.log(vix).diff().iloc[1:]
        x = dvix.to_numpy(dtype=float)
        x_dm = x - x.mean()
        var_x = float((x_dm ** 2).sum())
        if not np.isfinite(var_x) or var_x <= 0.0:
            return out

        betas: dict[str, float] = {}
        for t in ETFS:
            p = window[t]
            if p.isna().any() or (p <= 0).any():
                continue
            r = (p / p.shift(1) - 1.0).iloc[1:].to_numpy(dtype=float)
            beta = float((x_dm * (r - r.mean())).sum()) / var_x
            if np.isfinite(beta):
                betas[t] = beta

        if len(betas) < MIN_VALID:
            return out

        ranked = sorted(betas.items(), key=lambda kv: (kv[1], kv[0]))
        for t, _ in ranked[:N_SIDE]:
            out[t] = LEG_WEIGHT
        for t, _ in ranked[-N_SIDE:]:
            out[t] = -LEG_WEIGHT
        return out
