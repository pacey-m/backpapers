"""Black-Litterman commodity futures with carry and momentum views.

Paper: Jimenez Preciado, A. L., Ortiz-Ramirez, A. and Cantu-Esquivel, J. A.
(2026), "Machine-Learning Views, Geopolitical Risk and Black-Litterman
Allocation in Commodity Futures", Preprints.org.
doi:10.20944/preprints202612.1761.v1

Rules (meta.json "rules"):
1. Universe: the 15 futures listed. Rebalance at each month-end session (target
   weights are held until the next month-end).
2. Prior: compute each asset's daily return standard deviation over the last
   252 sessions. Prior weights w0_i are proportional to 1/vol_i and sum to 1
   (long-only).
3. Covariance: Sigma is the 252-session sample covariance of daily returns,
   multiplied by 21 to make it monthly.
4. Equilibrium returns: pi = delta * Sigma * w0 with delta = 2.5.
5. Signals per asset: carry = the annualised roll yield on the decision date;
   mom = the 252-session return, skipping the last 21 sessions. Compute
   cross-sectional z-scores of each across the 15 assets and set
   score_i = 0.5*z_carry + 0.5*z_mom, clipped to [-2, 2].
6. Views: absolute view on every asset, q_i = pi_i + 0.25 * score_i *
   sqrt(Sigma_ii), with P = identity. View uncertainty
   Omega = diag(tau * Sigma_ii) with tau = 0.05, scaled by
   1/(0.5 + 0.5*|score_i|) so that stronger views are more certain.
7. Posterior: mu = pi + tau*Sigma*(tau*Sigma + Omega)^-1 (q - pi).
8. Weights: raw = inverse(delta*Sigma) * mu. Set negative raw weights to 0
   (long-only) and normalise the rest to sum to 1. If all are non-positive,
   hold the prior weights.
9. Execution: the engine fills trades at the next session's close.

Implementation notes
* Returns are simple daily returns of the back-adjusted continuous series;
  carry is ctx.carry[ticker] (front vs next contract roll yield).
* Following the extraction notes, an asset is dropped from the cross-section
  if it has fewer than 300 priced sessions in the window. An asset missing
  from ctx.carry, or with zero volatility, is also dropped (simplest reading:
  it cannot be scored). Dropped assets get weight 0.
* mom = close 21 sessions ago / close 252 sessions ago - 1.
* Z-scores use the cross-sectional mean and sample std (ddof=1); a zero std
  gives z = 0 for that signal.
* Matrix inverses use numpy pinv; if Sigma is rank-deficient, 1e-8 * I is
  added to it first.
* The forced first decision (not a month-end) uses the same calculation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
SKIP = 21
MONTH = 21.0
DELTA = 2.5
TAU = 0.05
VIEW_SCALE = 0.25
SCORE_CLIP = 2.0
MIN_HISTORY = 300
RIDGE = 1e-8


def _zscore(x: pd.Series) -> pd.Series:
    sd = float(x.std(ddof=1))
    if not np.isfinite(sd) or sd <= 0.0:
        return pd.Series(0.0, index=x.index)
    return (x - x.mean()) / sd


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F",
        "LE=F", "HE=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}

        assets = [
            t for t in self.universe
            if t in prices.columns
            and int(prices[t].notna().sum()) >= MIN_HISTORY
            and t in ctx.carry
            and np.isfinite(float(ctx.carry[t]))
        ]
        if not assets:
            return out

        px = prices[assets]
        rets = px.pct_change().iloc[-WINDOW:]
        vol = rets.std(ddof=1)
        assets = [t for t in assets if np.isfinite(vol[t]) and vol[t] > 0.0]
        if not assets:
            return out
        px = px[assets]
        rets = rets[assets]
        vol = vol[assets]

        # Prior: inverse-volatility weights.
        inv = 1.0 / vol
        w0 = (inv / inv.sum()).to_numpy()

        # Monthly covariance.
        sigma = rets.cov(ddof=1).to_numpy() * MONTH
        n = len(assets)
        if np.linalg.matrix_rank(sigma) < n:
            sigma = sigma + RIDGE * np.eye(n)

        pi = DELTA * sigma @ w0

        # Signals.
        carry = pd.Series({t: float(ctx.carry[t]) for t in assets})
        mom = px.iloc[-1 - SKIP] / px.iloc[-1 - WINDOW] - 1.0
        score = (0.5 * _zscore(carry) + 0.5 * _zscore(mom[assets]))
        score = score.clip(-SCORE_CLIP, SCORE_CLIP).fillna(0.0).to_numpy()

        # Views (P = I).
        diag = np.diag(sigma)
        q = pi + VIEW_SCALE * score * np.sqrt(np.maximum(diag, 0.0))
        omega = np.diag(TAU * diag / (0.5 + 0.5 * np.abs(score)))

        # Posterior.
        ts = TAU * sigma
        mu = pi + ts @ np.linalg.pinv(ts + omega) @ (q - pi)

        # Mean-variance weights, long-only, normalised.
        raw = np.linalg.pinv(DELTA * sigma) @ mu
        raw = np.where(np.isfinite(raw), raw, 0.0)
        pos = np.maximum(raw, 0.0)
        total = float(pos.sum())
        w = pos / total if total > 0.0 else w0

        for t, wi in zip(assets, w):
            out[t] = float(wi)
        return out
