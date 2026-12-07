"""Beta-tilted single-index score: top-13 S&P 500 stocks.

Paper: Varner, J. D. (2026), "Interpretable Allocation and Model-Predictive
Rebalancing of Equity Portfolios, Tested on Real and Synthetic Markets",
arXiv:2611.03022.

Rules (meta.json "rules"):
1. Universe: on each rebalance date (last session of each month), take the
   S&P 500 members that have a complete price history over the trailing 253
   sessions (252 daily returns). SPY is used only for signals and its weight
   is always 0.
2. Daily growth rates: for every stock i and for SPY,
   g(t) = 252 * ln(P(t)/P(t-1)), using adjusted closes.
3. Single-index fit: over the trailing 252 daily growth rates, regress each
   stock's g_i on SPY's g_M with an intercept, using exponentially weighted
   least squares. The weight on the observation k days before the decision
   date (k=0 for the decision date) is 0.5^(k/63), a half-life of 63
   sessions. This gives alpha_i (per year) and beta_i.
4. Market growth average gM: the exponential moving average of SPY's daily
   growth rate g_M with span 252 (smoothing factor 2/253), computed
   recursively over all available history up to the decision date.
5. Market state xi = -21.23 * (EMA21/EMA63 - 1), where EMA21 and EMA63 are
   exponential moving averages of SPY's close with spans 21 and 63 sessions
   (adjust=False), computed over all available history. xi is positive when
   the 21-day average is below the 63-day average (falling market).
6. Score: gamma_i = tanh( (alpha_i + beta_i * gM) / max(|beta_i|, 0.1)^xi ).
7. Selection: rank all eligible stocks by gamma_i and keep the 13 highest.
   Drop any of the 13 with gamma_i <= 0, and do not replace them. If none has
   a positive score, hold 100% cash.
8. Weights (Cobb-Douglas with a cap): set each kept stock's weight in
   proportion to gamma_i, summing to 1. Cap each weight at 0.115. Set any
   weight above the cap to the cap, re-spread the remaining budget over the
   uncapped names in proportion to gamma_i, and repeat until no weight
   exceeds the cap. If every name is capped, the leftover stays in cash.
9. Volatility cap: Sigma = sigma_M^2 * beta beta' + Omega, with sigma_M^2
   SPY's exponentially weighted variance of daily log returns (half-life 63,
   trailing 252 sessions), beta the EWLS betas, and Omega the sample
   covariance of residuals e_i(s) = r_i(s) - alpha_i/252 - beta_i * r_M(s)
   over the trailing 126 sessions (daily log returns). Annualised volatility
   is sqrt(252 * w' Sigma w); if above 0.173, scale all weights by
   0.173 / that volatility.
10. Capital not invested after the cap and volatility scaling is cash. Long
    only, rebalanced to these targets at every month-end.

Implementation notes
* lookback = 300 sessions. "All available history" for the SPY EMAs (rules 4
  and 5) is the window passed in; EMAs use adjust=False starting from its
  first row.
* EWLS: weighted means, then beta = sum(w dx dy) / sum(w dx^2) and
  alpha = mean_w(y) - beta * mean_w(x), in annualised growth units.
* sigma_M^2 is the weighted variance about the weighted mean,
  sum(w (r - m)^2) / sum(w). Omega uses np.cov (ddof=1) plus 1e-10 on the
  diagonal for numerical stability.
* Ties in gamma are broken by ticker name. Stocks with any NaN or a
  non-positive price in the trailing 253 closes, or a non-finite score, are
  skipped. If SPY lacks 253 clean closes, the portfolio is all cash.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
FIT_ROWS = 253          # closes -> 252 daily returns
HALF_LIFE = 63.0
ANN = 252.0
GM_SPAN = 252
EMA_FAST = 21
EMA_SLOW = 63
GAIN = 21.23
BETA_FLOOR = 0.1
N_HOLD = 13
CAP = 0.115
VOL_CAP = 0.173
RESID_WINDOW = 126
DIAG_EPS = 1e-10


def _water_fill(gamma: np.ndarray, cap: float) -> np.ndarray:
    """Score-proportional weights summing to 1 with each weight capped."""
    n = len(gamma)
    w = np.zeros(n)
    capped = np.zeros(n, dtype=bool)
    while True:
        free = ~capped
        if not free.any():
            break
        budget = 1.0 - cap * capped.sum()
        w[capped] = cap
        w[free] = budget * gamma[free] / gamma[free].sum()
        over = free & (w > cap + 1e-12)
        if not over.any():
            break
        capped = capped | over
    w[capped] = cap
    return w


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns:
            return {}
        spy_all = prices[MARKET].dropna()
        if len(spy_all) < FIT_ROWS or (spy_all <= 0).any():
            return {}

        window = prices.iloc[-FIT_ROWS:]
        spy_win = window[MARKET]
        if spy_win.isna().any():
            return {}

        stocks = [c for c in window.columns if c != MARKET]
        block = window[stocks]
        ok = block.notna().all() & (block > 0).all()
        eligible = sorted(ok.index[ok.to_numpy()])
        if not eligible:
            return {}

        # Daily log returns (252 rows) and growth rates.
        r_m = np.diff(np.log(spy_win.to_numpy(dtype=float)))
        r_s = np.diff(np.log(block[eligible].to_numpy(dtype=float)), axis=0)
        x = ANN * r_m
        y = ANN * r_s

        # EWLS weights: k = 0 for the decision date (last row).
        n_obs = len(x)
        k = np.arange(n_obs - 1, -1, -1, dtype=float)
        wt = 0.5 ** (k / HALF_LIFE)
        sw = wt.sum()
        mx = float((wt * x).sum() / sw)
        my = (wt[:, None] * y).sum(axis=0) / sw
        dx = x - mx
        sxx = float((wt * dx * dx).sum())
        if sxx <= 0.0:
            return {}
        beta = (wt[:, None] * dx[:, None] * (y - my)).sum(axis=0) / sxx
        alpha = my - beta * mx

        # Market signals over the whole window.
        g_all = ANN * np.log(spy_all).diff().dropna()
        g_m = float(g_all.ewm(span=GM_SPAN, adjust=False).mean().iloc[-1])
        ema_fast = float(spy_all.ewm(span=EMA_FAST, adjust=False).mean().iloc[-1])
        ema_slow = float(spy_all.ewm(span=EMA_SLOW, adjust=False).mean().iloc[-1])
        xi = -GAIN * (ema_fast / ema_slow - 1.0)

        denom = np.maximum(np.abs(beta), BETA_FLOOR) ** xi
        gamma = np.tanh((alpha + beta * g_m) / denom)

        scores = pd.DataFrame({"ticker": eligible, "gamma": gamma})
        scores = scores[np.isfinite(scores["gamma"])]
        scores = scores.sort_values(["gamma", "ticker"], ascending=[False, True])
        top = scores.head(N_HOLD)
        top = top[top["gamma"] > 0.0]
        if top.empty:
            return {}

        idx = [eligible.index(t) for t in top["ticker"]]
        g_sel = top["gamma"].to_numpy(dtype=float)
        w = _water_fill(g_sel, CAP)

        # Volatility cap.
        rm_mean = float((wt * r_m).sum() / sw)
        sigma_m2 = float((wt * (r_m - rm_mean) ** 2).sum() / sw)
        b_sel = beta[idx]
        a_daily = alpha[idx] / ANN
        resid = (r_s[-RESID_WINDOW:, idx]
                 - a_daily[None, :]
                 - b_sel[None, :] * r_m[-RESID_WINDOW:, None])
        omega = np.atleast_2d(np.cov(resid, rowvar=False))
        sigma = sigma_m2 * np.outer(b_sel, b_sel) + omega + DIAG_EPS * np.eye(len(idx))
        port_var = float(w @ sigma @ w)
        if np.isfinite(port_var) and port_var > 0.0:
            vol = float(np.sqrt(ANN * port_var))
            if vol > VOL_CAP:
                w = w * (VOL_CAP / vol)

        out: dict[str, float] = {MARKET: 0.0}
        for t, wi in zip(top["ticker"], w):
            if np.isfinite(wi) and wi > 0.0:
                out[str(t)] = float(wi)
        return out
