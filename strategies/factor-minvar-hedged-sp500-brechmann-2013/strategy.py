"""Market-factor idiosyncratic-risk minimum-variance basket, beta-hedged
(a proxy of the vine copula market-sector model).

Paper: Brechmann, E. and Czado, C. (2013), "Risk management with
high-dimensional vine copulas: An analysis of the Euro Stoxx 50",
Statistics & Risk Modeling. doi:10.1524/strm.2013.2002

Rules (meta.json "rules"):
1. At each month-end, take the current S&P 500 members that have at least 250
   daily closes of history.
2. Compute daily simple returns over the last 250 sessions. The market factor
   is the equal-weighted average return of the members each day.
3. For each stock, regress its daily returns on the market factor (OLS with
   intercept). Take the slope as beta and the residual variance as
   idiosyncratic variance.
4. Select the 30 stocks with the lowest idiosyncratic variance.
5. Long weights are proportional to 1/idiosyncratic variance among the
   selected stocks, normalised to sum to 1.0, with no single stock above 10%.
   Redistribute any excess pro rata.
6. Compute the basket beta as the weighted sum of the stocks' betas to the
   equal-weight market factor. Clip it to the range [0, 1].
7. Short SPY with weight equal to the clipped basket beta. Gross exposure is
   therefore at most 2.
8. Hold until the next month-end rebalance. Non-selected stocks have weight 0.

Implementation notes
* 250 returns need 251 closes. A member is eligible only if all of its last
  251 closes are present (so none of its 250 returns is NaN); others are
  dropped, as the extraction notes ask.
* The market factor is the equal-weighted mean of the eligible members'
  returns each day (SPY is never part of it; it is only the hedge).
* Residual variance = sum of squared OLS residuals / (250 - 2). The divisor
  does not change the ranking or the normalised weights. A stock with zero
  residual variance cannot be inverse-weighted and is skipped.
* If fewer than 30 stocks are eligible, all of them are used. The 10% cap is
  applied iteratively: capped stocks are fixed at 10% and their excess is
  spread pro rata over the uncapped ones. If fewer than 10 stocks were selected
  the cap cannot be met with a full basket; then each stock is held at 10% and
  the rest stays in cash (practically never happens with the S&P 500).
* Ties in idiosyncratic variance are broken by ticker.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the window ending there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
WINDOW = 250          # daily returns in the regression
N_STOCKS = 30
MAX_WEIGHT = 0.10


def _cap_weights(raw: pd.Series, cap: float) -> pd.Series:
    w = raw / raw.sum()
    if len(w) * cap < 1.0:
        return pd.Series(cap, index=w.index)
    capped = pd.Series(False, index=w.index)
    for _ in range(len(w) + 1):
        over = (w > cap + 1e-12) & ~capped
        if not over.any():
            break
        capped = capped | over
        free = raw[~capped]
        remaining = 1.0 - cap * float(capped.sum())
        w = pd.Series(cap, index=w.index)
        w[~capped] = free / free.sum() * remaining
    return w


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = prices.drop(columns=[HEDGE], errors="ignore").iloc[-(WINDOW + 1):]
        if len(stocks) < WINDOW + 1:
            return {}
        stocks = stocks.loc[:, stocks.notna().all() & (stocks > 0).all()]
        if stocks.shape[1] < 2:
            return {}

        rets = stocks.pct_change().iloc[1:]
        market = rets.mean(axis=1)

        mc = market - market.mean()
        rc = rets - rets.mean()
        denom = float((mc ** 2).sum())
        if denom <= 0.0:
            return {}
        beta = rc.mul(mc, axis=0).sum() / denom
        resid = rc - np.outer(mc.to_numpy(), beta.to_numpy())
        idio = (resid ** 2).sum() / (WINDOW - 2)
        idio = idio[np.isfinite(idio) & (idio > 0)]
        if idio.empty:
            return {}

        idio = idio.sort_index().sort_values(kind="mergesort")
        chosen = idio.iloc[:N_STOCKS]

        w = _cap_weights(1.0 / chosen, MAX_WEIGHT)
        basket_beta = float((w * beta[w.index]).sum())
        hedge = min(max(basket_beta, 0.0), 1.0)

        out = {t: float(v) for t, v in w.items()}
        if HEDGE in prices.columns:
            out[HEDGE] = -hedge
        return out
