"""Mean-variance combination of Fama-MacBeth pure-play portfolios (price characteristics).

Paper: Schreindorfer, D. (2026), "The Cost of Compression: A Benchmark for
Latent Factor Models", SSRN Working Paper. doi:10.2139/ssrn.7697602

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, the current S&P 500 members whose
   closes have no missing values over the last 253 sessions. SPY is used only as
   the market series for beta and always has weight 0.
2. Characteristics, computed for each stock at a given month-end s from daily
   closes up to s: (1) momentum = close 21 sessions ago / close 252 sessions ago
   - 1; (2) short-term reversal = close at s / close 21 sessions ago - 1;
   (3) volatility = standard deviation of the last 63 daily returns; (4) market
   beta = OLS slope of the last 252 daily stock returns on SPY daily returns;
   (5) 52-week-high ratio = close at s / maximum close over the last 252
   sessions; (6) MAX = largest daily return over the last 21 sessions.
3. Standardisation: at each month-end s, replace each characteristic by its
   cross-sectional rank (average rank for ties) divided by the number of stocks,
   then subtract the cross-sectional mean, so values lie in about [-0.5, 0.5].
4. Pure-play portfolios: build the matrix X(s) with a column of ones followed by
   the 6 standardised characteristics (one row per eligible stock). Compute
   P(s) = (X'X)^-1 X'. Rows 2 to 7 of P(s) are the stock weights of the 6
   pure-play portfolios. Each is dollar-neutral, has unit exposure to its own
   characteristic and zero exposure to the other five.
5. Pure-play return history: for each of the most recent 12 completed month-ends
   s before the decision date (each needing 253 sessions of history), take the
   pure-play weights P(s). Keep them fixed (no drift) and apply them to the
   stocks' simple daily returns from the session after s through the next
   month-end. This gives daily returns for the 6 pure plays. Only stocks with
   complete closes over both the characteristic window and the holding window
   are used for that month-end.
6. If fewer than 6 such past months are available, hold no positions (all
   weights 0).
7. Tangency weights: from the stacked daily pure-play returns, compute the mean
   vector mu and the sample covariance S. Shrink the covariance to
   Sigma = 0.5*S + 0.5*diag(S). Set the factor weights to b = Sigma^-1 mu.
8. Scaling: compute the ex-ante daily volatility sigma = sqrt(b' Sigma b).
   Multiply b by c = (0.10 / sqrt(252)) / sigma, which targets 10% annualised
   volatility.
9. Stock weights on the decision date: compute today's pure-play weights P(t)
   from today's characteristics. Each stock's target weight is the sum over the
   6 pure plays of c*b_k times that stock's weight in pure play k. The portfolio
   is dollar-neutral long-short; stocks outside the eligible set get weight 0.
10. If the sum of absolute stock weights exceeds 2, scale all weights down
    proportionally so that it equals 2. Remaining capital stays in cash earning
    nothing. Rebalance at every month-end.

Implementation notes
* Month-ends are the last session of each calendar month in the window; the
  decision date is the last row. Past month-ends are all month-ends before the
  decision date's month; each one's holding window runs to the next month-end
  (the last one's ends at the decision date). On the engine's forced first
  decision (not a month-end) the same logic applies with today as the window end.
* Past month-ends need index position >= 252 in the window (253 closes); with
  lookback = 500 (the index-universe limit) about 11-12 are available.
* Past pure-play returns use only stocks that are index members today (columns
  of ``prices``), as noted in the meta deviations.
* (X'X)^-1 X' is computed with numpy.linalg.pinv. Stocks with a non-finite
  characteristic are dropped. Volatility uses the sample std (ddof=1); the
  covariance S is the sample covariance (ddof=1). Beta is cov/var of the 252
  aligned daily returns.
* A month whose SPY closes are incomplete, or with fewer than 8 usable stocks,
  is skipped. If Sigma is singular or b'Sigma b <= 0, all weights are 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
HIST = 253            # closes needed for the characteristics
N_MONTHS = 12         # past month-ends used for estimation
MIN_MONTHS = 6
SHRINK = 0.5
TARGET_VOL = 0.10
MAX_GROSS = 2.0
MIN_STOCKS = 8


def _pure_play(closes: np.ndarray, mkt: np.ndarray) -> tuple[np.ndarray, np.ndarray] | None:
    """closes: (253, n) complete closes; mkt: (253,). Returns (P[1:7], mask of used stocks)."""
    rets = closes[1:] / closes[:-1] - 1.0
    mret = mkt[1:] / mkt[:-1] - 1.0
    mom = closes[-22] / closes[0] - 1.0
    rev = closes[-1] / closes[-22] - 1.0
    vol = rets[-63:].std(axis=0, ddof=1)
    mdm = mret - mret.mean()
    mvar = float((mdm ** 2).sum())
    if mvar <= 0.0:
        return None
    beta = (mdm[:, None] * (rets - rets.mean(axis=0))).sum(axis=0) / mvar
    high = closes[-1] / closes[-252:].max(axis=0)
    mx = rets[-21:].max(axis=0)
    chars = np.column_stack([mom, rev, vol, beta, high, mx])
    mask = np.isfinite(chars).all(axis=1)
    n = int(mask.sum())
    if n < MIN_STOCKS:
        return None
    ranks = pd.DataFrame(chars[mask]).rank(axis=0, method="average").to_numpy() / n
    z = ranks - ranks.mean(axis=0)
    x = np.column_stack([np.ones(n), z])
    p = np.linalg.pinv(x)
    return p[1:], mask


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zero = {MARKET: 0.0}
        if MARKET not in prices.columns or len(prices) < HIST:
            return zero
        stocks = [c for c in prices.columns if c != MARKET]
        if not stocks:
            return zero
        px = prices[stocks].to_numpy(dtype=float)
        mkt = prices[MARKET].to_numpy(dtype=float)
        complete = np.isfinite(px) & (px > 0)
        mkt_ok = np.isfinite(mkt) & (mkt > 0)

        periods = prices.index.to_period("M")
        is_me = np.append(np.asarray(periods[1:] != periods[:-1]), True)
        pos = np.flatnonzero(is_me)
        pairs = [(int(pos[k]), int(pos[k + 1])) for k in range(len(pos) - 1) if pos[k] >= HIST - 1]
        pairs = pairs[-N_MONTHS:]

        blocks = []
        for i, j in pairs:
            lo = i - (HIST - 1)
            if not mkt_ok[lo:i + 1].all():
                continue
            cols = np.flatnonzero(complete[lo:j + 1].all(axis=0))
            if len(cols) < MIN_STOCKS:
                continue
            res = _pure_play(px[lo:i + 1, cols], mkt[lo:i + 1])
            if res is None:
                continue
            p, mask = res
            sub = px[i:j + 1, cols[mask]]
            r = sub[1:] / sub[:-1] - 1.0
            blocks.append(r @ p.T)
        if len(blocks) < MIN_MONTHS:
            return zero

        f = np.vstack(blocks)
        if f.shape[0] < 2 or not np.isfinite(f).all():
            return zero
        mu = f.mean(axis=0)
        s = np.cov(f, rowvar=False, ddof=1)
        sigma = SHRINK * s + (1.0 - SHRINK) * np.diag(np.diag(s))
        try:
            b = np.linalg.solve(sigma, mu)
        except np.linalg.LinAlgError:
            return zero
        var = float(b @ sigma @ b)
        if not math.isfinite(var) or var <= 0.0:
            return zero
        c = (TARGET_VOL / math.sqrt(252.0)) / math.sqrt(var)

        # Today's pure plays
        lo = len(prices) - HIST
        if not mkt_ok[lo:].all():
            return zero
        cols = np.flatnonzero(complete[lo:].all(axis=0))
        if len(cols) < MIN_STOCKS:
            return zero
        res = _pure_play(px[lo:, cols], mkt[lo:])
        if res is None:
            return zero
        p, mask = res
        w = (c * b) @ p
        if not np.isfinite(w).all():
            return zero
        gross = float(np.abs(w).sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)

        used = cols[mask]
        out: dict[str, float] = {stocks[k]: float(wk) for k, wk in zip(used, w)}
        out[MARKET] = 0.0
        return out
