"""PCA residual reversal statistical arbitrage (Avellaneda-Lee s-score proxy).

Paper: Zhu, E., Zhu, M., Martin, B. and Cucuringu, M. (2026), "Graph-Informed
Deep Factor Model for Statistical Arbitrage", arXiv:2611.34209. Only the
classical PCA-residual baseline with the Avellaneda-Lee-style rule is tested.

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Decide every session (D).
2. Window: take the last 252 sessions of daily simple returns. Keep only stocks
   with complete returns over the window and drop the rest for that day.
3. Factors: compute the correlation matrix of the standardised window returns
   and take its top K=15 eigenvectors. Form the factor return series as
   F_t = sum over stocks of (eigenvector weight / stock window volatility) x
   stock return.
4. Residuals: for each stock, regress its 252-day returns on the 15 factor
   return series with OLS and an intercept, and keep the residual series.
5. Signal: s_i = (residual return on the decision date) / (standard deviation
   of that stock's residuals over the last 60 sessions).
6. Entry: open a long if s_i < -1.25 and a short if s_i > +1.25.
7. Exit: close a long once s_i > -0.5 and a short once s_i < +0.5. Between those
   points keep the existing position, so the previous day's position set is the
   state. Close any position whose stock leaves the universe or lacks data.
8. Sizing: split gross exposure of 1.0 equally between the long side (total
   +0.5, equal weights) and the short side (total -0.5, equal weights). If one
   side is empty, hold only the other at its own 0.5 total. If both are empty,
   hold cash.
9. Trades fill at the next session's close under the engine's standard cost.
   Cash earns nothing.

Implementation notes
* State (the previous position set) is read from ctx.holdings: a positive
  weight is a long, a negative weight a short. Nothing is stored on self, so the
  strategy stays deterministic.
* lookback = 260 sessions: 253 closes give the 252 daily returns. (The
  extraction note suggested a 700-session window, but only the last 252
  returns are used and index universes allow at most about 500.)
* A stock is eligible only if all 253 closes in the window are present and its
  window volatility is positive. Held stocks that are not eligible, or whose
  s-score is not finite, are closed (rule 7).
* Standard deviations use ddof=1. Eigenvectors come from numpy.linalg.eigh;
  their sign does not affect the residuals. One lstsq call regresses all
  stocks at once.
* A held position that hits its exit and at the same time meets the opposite
  entry threshold is flipped (closed, then the entry rule applies to the now
  flat stock), the simplest reading of rules 6-7.
* Both sides are re-set to equal weights every session (rule 8), so surviving
  positions are rebalanced daily.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
K_FACTORS = 15
RESID_STD_WINDOW = 60
ENTRY = 1.25
EXIT = 0.5
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1:
            return {}
        window = window.loc[:, window.notna().all()]
        window = window.loc[:, (window > 0).all()]
        rets = window.pct_change().iloc[1:]
        vol = rets.std(ddof=1)
        rets = rets.loc[:, vol > 0]
        tickers = sorted(rets.columns)
        if len(tickers) <= K_FACTORS + 2:
            return {}
        r = rets[tickers].to_numpy(dtype=float)
        mu = r.mean(axis=0)
        sigma = r.std(axis=0, ddof=1)

        z = (r - mu) / sigma
        corr = (z.T @ z) / (WINDOW - 1)
        _, eigvec = np.linalg.eigh(corr)
        top = eigvec[:, ::-1][:, :K_FACTORS]
        factors = r @ (top / sigma[:, None])

        x = np.column_stack([np.ones(WINDOW), factors])
        beta, _, _, _ = np.linalg.lstsq(x, r, rcond=None)
        resid = r - x @ beta
        resid_std = resid[-RESID_STD_WINDOW:].std(axis=0, ddof=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            s_arr = resid[-1] / resid_std
        s = {t: float(v) for t, v in zip(tickers, s_arr) if np.isfinite(v)}

        longs: list[str] = []
        shorts: list[str] = []
        for t in sorted(s):
            score = s[t]
            held = ctx.holdings.get(t, 0.0)
            if held > 0 and score <= -EXIT:
                longs.append(t)
            elif held < 0 and score >= EXIT:
                shorts.append(t)
            elif score < -ENTRY:
                longs.append(t)
            elif score > ENTRY:
                shorts.append(t)

        out: dict[str, float] = {}
        if longs:
            w = SIDE_GROSS / len(longs)
            out.update({t: float(w) for t in longs})
        if shorts:
            w = -SIDE_GROSS / len(shorts)
            out.update({t: float(w) for t in shorts})
        return out
