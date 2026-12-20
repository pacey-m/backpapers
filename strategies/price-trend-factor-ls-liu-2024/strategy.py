"""Moving-average trend factor, long-short S&P 500 stocks (price-only proxy).

Paper: Liu, Y., Zhou, G. and Zhu, Y. (2024), "Trend Factor in China: The Role of
Large Individual Trading", The Review of Asset Pricing Studies.
doi:10.1093/rapstu/raae003

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide on the last session
   of each week.
2. For each stock and each date t, compute simple moving averages of the
   adjusted close over lags L = 3, 5, 10, 20, 50, 100, 200 sessions, each divided
   by the close on date t. This gives 7 ratios per stock.
3. For each of the previous 52 weekly decision dates s (needing about 460
   sessions of history), run a cross-sectional OLS of each stock's return from s
   to the next weekly date on its 7 ratios at s, with an intercept. Winsorise
   ratios and returns at the 1st and 99th percentiles within each
   cross-section. Use only stocks with complete data.
4. Average the 52 weekly slope vectors (excluding the intercept) to get the
   expected-return coefficients. Do not use the regression for the current
   week, because its return is unknown.
5. Compute each current stock's expected return as the averaged coefficients
   times its current 7 ratios.
6. Rank stocks by expected return. Go long the top decile with equal weights
   summing to +1.0 and short the bottom decile with equal weights summing to
   -1.0. Gross exposure is 2, with no cash.
7. Trades execute at the next session's close. Stocks without full data for
   200 sessions are excluded.

Implementation notes
* Weekly dates are the last session of each calendar week inside the window;
  the decision date t (the last row) is always the latest one, including the
  engine's forced first decision, which need not be a week-end.
* Regression s uses ratios built from closes up to s only and the label
  close(next weekly date) / close(s) - 1; the last label ends at t, so no
  future data is used. The regression starting at t is not run.
* A stock enters a cross-section only if all 7 ratios and its return are
  finite (a moving average with any missing close is missing), so stocks
  without 200 sessions of complete data are excluded both from regressions and
  from the current ranking.
* Each cross-section needs at least MIN_STOCKS stocks. If fewer than
  MIN_REGRESSIONS (26) regressions are available, return None (no change).
* Winsorising applies to the regression cross-sections only; current ratios
  are used as they are (the rules do not mention winsorising them).
* The intercept does not change the ranking, so it is ignored. Ties are
  broken by ticker. Decile size = floor(N / 10), at least 1.
* The columns are today's members, so past regressions use today's members
  that were priced at s (the engine supplies no prices for former members).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LAGS = (3, 5, 10, 20, 50, 100, 200)
N_WEEKS = 52
MIN_REGRESSIONS = 26
MIN_STOCKS = 30
WINSOR = (1.0, 99.0)
DECILE = 0.10


def _ratios(arr: np.ndarray, i: int) -> np.ndarray:
    """(n_stocks, 7) moving-average-to-close ratios at row i, NaN if incomplete."""
    n = arr.shape[1]
    close = arr[i]
    out = np.full((n, len(LAGS)), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        for k, lag in enumerate(LAGS):
            if i + 1 >= lag:
                out[:, k] = arr[i - lag + 1:i + 1].mean(axis=0) / close
    out[~np.isfinite(out)] = np.nan
    return out


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 480

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        arr = prices.to_numpy(dtype=float)
        n_rows = arr.shape[0]
        if n_rows < max(LAGS) + 2:
            return None

        periods = prices.index.to_period("W")
        is_last = np.append(np.asarray(periods[1:] != periods[:-1]), True)
        week_pos = np.flatnonzero(is_last)
        week_pos = week_pos[-(N_WEEKS + 1):]

        slopes = []
        for s, nxt in zip(week_pos[:-1], week_pos[1:]):
            x = _ratios(arr, int(s))
            with np.errstate(invalid="ignore", divide="ignore"):
                y = arr[nxt] / arr[s] - 1.0
            ok = np.isfinite(x).all(axis=1) & np.isfinite(y)
            if ok.sum() < MIN_STOCKS:
                continue
            xs, ys = x[ok], y[ok]
            lo, hi = np.percentile(xs, WINSOR, axis=0)
            xs = np.clip(xs, lo, hi)
            ylo, yhi = np.percentile(ys, WINSOR)
            ys = np.clip(ys, ylo, yhi)
            design = np.column_stack([np.ones(len(ys)), xs])
            coef, *_ = np.linalg.lstsq(design, ys, rcond=None)
            if np.isfinite(coef).all():
                slopes.append(coef[1:])

        if len(slopes) < MIN_REGRESSIONS:
            return None
        beta = np.mean(np.vstack(slopes), axis=0)

        current = _ratios(arr, n_rows - 1)
        expected = current @ beta
        ok = np.isfinite(current).all(axis=1) & np.isfinite(expected)
        score = pd.Series(expected[ok], index=prices.columns[ok])
        if len(score) < 2:
            return None

        score = score.sort_index(kind="stable").sort_values(ascending=False, kind="stable")
        n = max(1, int(len(score) * DECILE))
        longs = score.index[:n]
        shorts = score.index[-n:]

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = 1.0 / n
        for t in shorts:
            out[str(t)] = -1.0 / n
        return out
