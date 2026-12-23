"""Fama-MacBeth price-characteristic long-short on S&P 500.

Paper: Green, J., Hand, J. R. M. and Zhang, F. (2017), "The Characteristics
that Provide Independent Information about Average U.S. Monthly Stock
Returns", Review of Financial Studies. doi:10.1093/rfs/hhx019

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each month-end decision date. Use adjusted
   daily closes.
2. Define a month as 21 sessions. At a month-end date T, characteristics are
   computed as of date s for each stock with complete data: (1) r1 = return
   over the last 21 sessions; (2) mom = return from 252 sessions ago to 21
   sessions ago; (3) vol = std of daily returns over the last 63 sessions;
   (4) beta = slope of daily stock returns on the cross-sectional equal-weight
   mean return of the members over the last 252 sessions; (5) maxret = largest
   daily return over the last 21 sessions; (6) hi52 = close / max close over
   the last 252 sessions.
3. At each date s, convert each characteristic to a cross-sectional rank
   scaled to [-0.5, 0.5].
4. Fama-MacBeth step: for s = T-21k with k = 1..12 (the 12 past month-end
   dates, so the forward return runs to T-21(k-1)), regress each stock's
   next-21-session return on the 6 ranked characteristics plus an intercept
   with OLS. Use the cross-section of stocks that are members at date T and
   have full data. Average the 12 slope vectors.
5. Compute each stock's score at T as the dot product of its ranked
   characteristics at T with the averaged slopes.
6. Go long the top decile by score with equal weights summing to +1.0, and
   short the bottom decile with equal weights summing to -1.0. Gross exposure
   is 2. Rebalance monthly and hold until the next month-end. Hold no cash
   weighting beyond that.

Implementation notes
* Dates are row positions in the window: T is the last row, s = T - 21k.
  Characteristics at s use the 253 closes from s-252 to s (252 daily returns).
  All 12 cross-sections would need 12*21 + 253 = 505 rows, but SP500 prices
  start 2016-01-04, which caps lookback at 502. With lookback = 502 the k = 12
  cross-section lacks the 252 sessions of history it needs, so the slopes are
  averaged over the k = 1..11 cross-sections that fit (the meta's "limited by
  the available price history" deviation).
* "Complete data" at s: all 253 closes from s-252 to s are present and
  positive (and, for a regression cross-section, the close at s+21 too).
  Ranks at s are taken among those stocks only. Only columns present at T
  (today's members) are available, so every cross-section uses T's members.
* The equal-weight "market" return for beta is the mean daily return across
  the available members (NaN skipped). hi52 uses the last 252 closes,
  including the close at s. vol uses the sample std (ddof = 1).
* Ranks use average ranks for ties, scaled as (rank-1)/(n-1) - 0.5.
* A cross-section (regression or scoring) with fewer than 50 valid stocks is
  skipped; if the scoring cross-section is too small or no regression is
  usable, return None (no change). Decile size = max(1, n // 10).
* Ties in score are broken by ticker (alphabetical) for determinism.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH = 21
YEAR = 252
VOL_WINDOW = 63
N_MONTHS = 12
MIN_STOCKS = 50
LOOKBACK = 502  # SP500 price history limit (ideal would be 505)
CHARS = ["r1", "mom", "vol", "beta", "maxret", "hi52"]


def _characteristics(prices: pd.DataFrame, i: int) -> pd.DataFrame:
    """Raw characteristics at row i for stocks with complete data."""
    full = prices.iloc[i - YEAR: i + 1]
    complete = full.notna().all() & (full > 0).all()
    window = full.loc[:, complete]
    if window.shape[1] == 0:
        return pd.DataFrame(columns=CHARS)
    rets = (window / window.shift(1) - 1.0).iloc[1:]
    all_rets = (full / full.shift(1) - 1.0).iloc[1:]
    mkt = all_rets.mean(axis=1, skipna=True)
    mc = mkt - mkt.mean()
    rc = rets - rets.mean()
    var_m = float((mc ** 2).sum())
    close = window.iloc[-1]
    out = pd.DataFrame({
        "r1": close / window.iloc[-1 - MONTH] - 1.0,
        "mom": window.iloc[-1 - MONTH] / window.iloc[0] - 1.0,
        "vol": rets.iloc[-VOL_WINDOW:].std(ddof=1),
        "beta": rc.mul(mc, axis=0).sum() / var_m if var_m > 0 else np.nan,
        "maxret": rets.iloc[-MONTH:].max(),
        "hi52": close / window.iloc[1:].max(),
    })
    out = out.replace([np.inf, -np.inf], np.nan).dropna()
    return out


def _rank_scale(chars: pd.DataFrame) -> pd.DataFrame:
    n = len(chars)
    return (chars.rank(method="average") - 1.0) / (n - 1) - 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        i_t = len(prices) - 1
        if i_t - YEAR < 0:
            return None

        slopes = []
        for k in range(1, N_MONTHS + 1):
            s = i_t - MONTH * k
            if s - YEAR < 0:
                break
            chars = _characteristics(prices, s)
            fwd = prices.iloc[s + MONTH] / prices.iloc[s] - 1.0
            fwd = fwd.reindex(chars.index).replace([np.inf, -np.inf], np.nan)
            chars = chars.loc[fwd.notna()]
            if len(chars) < MIN_STOCKS:
                continue
            ranked = _rank_scale(chars)
            x = np.column_stack([np.ones(len(ranked)), ranked[CHARS].to_numpy(dtype=float)])
            y = fwd.loc[ranked.index].to_numpy(dtype=float)
            coef = np.linalg.lstsq(x, y, rcond=None)[0]
            slopes.append(coef[1:])
        if not slopes:
            return None
        avg_slopes = np.mean(np.vstack(slopes), axis=0)

        chars_t = _characteristics(prices, i_t)
        if len(chars_t) < MIN_STOCKS:
            return None
        ranked_t = _rank_scale(chars_t)
        score = ranked_t[CHARS].to_numpy(dtype=float) @ avg_slopes
        df = pd.DataFrame({"ticker": ranked_t.index.astype(str), "score": score})
        df = df[np.isfinite(df["score"])]
        n = len(df)
        if n < MIN_STOCKS:
            return None
        d = max(1, n // 10)

        longs = df.sort_values(["score", "ticker"], ascending=[False, True])["ticker"].iloc[:d]
        shorts = df.sort_values(["score", "ticker"], ascending=[True, True])["ticker"].iloc[:d]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = 1.0 / d
        for t in shorts:
            out[t] = -1.0 / d
        return out
