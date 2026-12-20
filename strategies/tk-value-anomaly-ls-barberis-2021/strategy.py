"""Prospect theory value long-short on S&P 500 stocks.

Paper: Barberis, N., Jin, L. J. and Wang, B. (2021), "Prospect Theory and Stock
Market Anomalies", The Journal of Finance. doi:10.1111/jofi.13061

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (the engine provides their
   adjusted daily closes). Rebalance on the last session of each month.
2. For each stock with a full history over the last 480 sessions, build
   overlapping 21-session simple returns r_t = P_t/P_{t-21} - 1, using the last
   460 available such returns (about 480 sessions of prices). Drop stocks with
   missing data.
3. Compute the prospect-theory value TK of that empirical distribution, treating
   each of the n returns as equally likely (probability 1/n). Sort the returns
   ascending.
4. Value function: v(x)=x^0.88 for x>=0 and v(x)=-2.25*(-x)^0.88 for x<0.
   Weighting function: w(P)=P^d/(P^d+(1-P)^d)^(1/d), with d=0.61 for gains and
   d=0.69 for losses.
5. Gains: for the gain outcomes sorted descending, with decumulative probability
   G_i = (number of returns >= x_i)/n (including all better outcomes), the
   decision weight is pi_i = w+(G_i) - w+(G_{i-1}), with G_0 = 0. Losses: for the
   loss outcomes sorted ascending, with cumulative probability
   F_i = (number of returns <= x_i)/n, pi_i = w-(F_i) - w-(F_{i-1}), with
   F_0 = 0. TK = sum over all outcomes of pi_i * v(x_i).
6. Rank stocks by TK. Go long the decile with the lowest TK (equal weight, total
   +1.0) and short the decile with the highest TK (equal weight, total -1.0).
   Gross exposure is 2.
7. Hold until the next month-end rebalance; no other filters.

Implementation notes
* 460 overlapping 21-session returns need 481 prices, so the window is the last
  481 sessions (lookback = 481). A stock qualifies only if all 481 closes in the
  window are present and positive; others are skipped.
* TK is computed vectorised over stocks. In the ascending-sorted array of n
  returns, the outcome at 0-based position k has F = (k+1)/n if it is a loss and
  G = (n-k)/n if it is a gain, so the decision weights depend only on the
  position and the sign. With tied returns this rank-based assignment gives the
  same total weight on the tied value as the count-based definition, so TK is
  unchanged.
* Decile size = floor(N/10), minimum 5 (extraction notes). If fewer than 50
  stocks qualify (or the window is too short), the strategy returns None and
  keeps its previous positions (cash at the start).
* Ties in TK are broken deterministically by ticker.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 21
N_RETURNS = 460
WINDOW = N_RETURNS + HORIZON  # 481 prices
ALPHA = 0.88
LAMBDA = 2.25
D_GAIN = 0.61
D_LOSS = 0.69
MIN_STOCKS = 50
MIN_DECILE = 5


def _w(p: np.ndarray, d: float) -> np.ndarray:
    pd_ = np.power(p, d)
    return pd_ / np.power(pd_ + np.power(1.0 - p, d), 1.0 / d)


def _tk_values(returns: np.ndarray) -> np.ndarray:
    """TK value of each column of ``returns`` (n outcomes x m stocks)."""
    n = returns.shape[0]
    x = np.sort(returns, axis=0)
    k = np.arange(n, dtype=float)
    # Losses: F_k = (k+1)/n, F_prev = k/n.
    pi_loss = _w((k + 1.0) / n, D_LOSS) - _w(k / n, D_LOSS)
    # Gains: G_k = (n-k)/n, G_prev = (n-k-1)/n.
    pi_gain = _w((n - k) / n, D_GAIN) - _w((n - k - 1.0) / n, D_GAIN)
    is_loss = x < 0.0
    pi = np.where(is_loss, pi_loss[:, None], pi_gain[:, None])
    mag = np.power(np.abs(x), ALPHA)
    v = np.where(is_loss, -LAMBDA * mag, mag)
    return (pi * v).sum(axis=0)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW:
            return None
        window = prices.iloc[-WINDOW:]
        valid = window.notna().all() & (window > 0).all()
        cols = sorted(str(c) for c in window.columns[valid.to_numpy()])
        if len(cols) < MIN_STOCKS:
            return None

        px = window[cols].to_numpy(dtype=float)
        rets = px[HORIZON:] / px[:-HORIZON] - 1.0
        tk = pd.Series(_tk_values(rets), index=cols)
        tk = tk[np.isfinite(tk.to_numpy())]
        if len(tk) < MIN_STOCKS:
            return None

        ranked = tk.sort_index().sort_values(kind="mergesort")
        size = max(len(ranked) // 10, MIN_DECILE)
        longs = list(ranked.index[:size])
        shorts = list(ranked.index[-size:])
        w = 1.0 / size
        out: dict[str, float] = {t: w for t in longs}
        out.update({t: -w for t in shorts})
        return out
