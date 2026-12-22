"""Global financial cycle factor beta long-short.

Paper: Miranda-Agrippino, S. and Rey, H. (2015), "World Asset Markets and the
Global Financial Cycle", NBER Working Paper 21722.
(The paper has no trading rule; this long-short on global-factor beta is a
derived idea. See meta.json "replication".)

Rules (meta.json "rules"):
1. At each month-end, use the last 250 sessions of daily simple returns of the
   20 ETFs.
2. Standardise each ETF's return series (subtract its mean, divide by its
   standard deviation). Compute the first principal component of the 20 series
   from their correlation matrix (eigenvector of the largest eigenvalue). Orient
   it so the average loading is positive. The global factor is the daily series
   of standardised returns weighted by that eigenvector.
3. For each ETF, estimate its beta to the global factor by OLS of its raw daily
   returns on the factor over the same 250 sessions.
4. Rank the ETFs by beta. Go long the 6 lowest-beta ETFs and short the 6
   highest-beta ETFs.
5. Beta-neutral scaling: long weight of each long ETF is proportional to 1/beta,
   and short weight of each short ETF is proportional to 1/beta. Scale the long
   leg to a total of +1.0 and the short leg to -1.0. Use the beta floor 0.1 for
   the divisor. This gives gross exposure 2.0.
6. Hold the positions until the next month-end, when the ranks and weights are
   recomputed. Remaining ETFs get weight 0. Cash earns nothing.

Implementation notes
* 250 returns need 251 closes; lookback = 260 leaves a margin. If fewer than
  251 closes are available, the rebalance is skipped (return None, keep
  positions), as the extraction notes ask.
* ETFs with any missing price in the window, or a zero return standard
  deviation, are dropped before the PCA. If fewer than 12 ETFs remain, the
  rebalance is skipped.
* Standard deviations use ddof=1; the correlation matrix is Z'Z/(n-1), whose
  top eigenvector comes from numpy.linalg.eigh. The sign is fixed so the sum
  (hence the average) of loadings is positive.
* Beta = cov(raw return, factor) / var(factor). The divisor for scaling is
  max(beta, 0.1). Ties in beta are broken by ticker name.
* The engine's forced first decision (not a month-end) is treated like a
  month-end: the same computation on the latest 250 sessions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
N_LEG = 6
BETA_FLOOR = 0.1
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWY", "EWT", "EWZ",
        "EWW", "EWI", "EWP", "EWQ", "EWD", "EWL", "INDA", "EZA", "EEM", "SPY",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        window = prices.iloc[-(WINDOW + 1):]
        window = window.loc[:, window.notna().all()]
        rets = window.pct_change().iloc[1:]
        std = rets.std(ddof=1)
        rets = rets.loc[:, (std > 0.0) & np.isfinite(std)]
        if rets.shape[1] < 2 * N_LEG:
            return None

        r = rets.to_numpy(dtype=float)
        n = r.shape[0]
        z = (r - r.mean(axis=0)) / r.std(axis=0, ddof=1)
        corr = z.T @ z / (n - 1)
        _, vecs = np.linalg.eigh(corr)
        v = vecs[:, -1]
        if v.sum() < 0.0:
            v = -v
        factor = z @ v

        f_dm = factor - factor.mean()
        var_f = float(f_dm @ f_dm)
        if var_f <= 0.0:
            return None
        betas = ((r - r.mean(axis=0)).T @ f_dm) / var_f
        beta = pd.Series(betas, index=rets.columns)

        ranked = beta.sort_index().sort_values(kind="stable")
        longs = ranked.iloc[:N_LEG]
        shorts = ranked.iloc[-N_LEG:]

        inv_long = 1.0 / np.maximum(longs, BETA_FLOOR)
        inv_short = 1.0 / np.maximum(shorts, BETA_FLOOR)

        out = {t: 0.0 for t in self.universe}
        for t, x in (inv_long / inv_long.sum() * LEG_GROSS).items():
            out[t] = float(x)
        for t, x in (inv_short / inv_short.sum() * LEG_GROSS).items():
            out[t] = -float(x)
        return out
