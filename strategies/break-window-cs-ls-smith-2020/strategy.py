"""Cross-sectional common-break window return forecast, long-short.

Paper: Smith, S. C. and Timmermann, A. (2020), "Break Risk", Review of
Financial Studies. doi:10.1093/rfs/hhaa084

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the last 500
   sessions of adjusted closes. Keep stocks with complete history in the
   window and compute daily simple returns.
2. At each month-end, scan candidate break dates t from session 60 to session
   N-60 of the window (N = number of return days, up to 499).
3. For each stock i and candidate t, compute the squared two-sample
   t-statistic comparing its mean daily return before t with its mean after t
   (pooled variance). Average this over stocks to get C(t).
4. Break date = the t that maximises C(t), provided max C(t) exceeds 1.5 (the
   average squared t-statistic under no break is about 1). Otherwise there is
   no break and the whole window is used.
5. Forecast for each stock = its mean daily return from the break date to the
   decision date (or over the whole window if no break).
6. Rank stocks by forecast. Go long the top decile with equal weights summing
   to +1.0 and short the bottom decile with equal weights summing to -1.0.
7. Hold until the next month-end. Trades execute at the next session's close
   under engine rules. Cash is uninvested.

Implementation notes
* Returns are indexed 0..N-1 within the window. A candidate break t splits
  them into "before" = returns 0..t-1 (t days) and "after" = returns t..N-1
  (N-t days), for t = 60..N-60, so each side has at least 60 days. The
  post-break forecast is the mean of returns t..N-1.
* The scan is vectorised with cumulative sums of returns and squared returns
  over the (days x stocks) matrix. Pooled variance uses n1 + n2 - 2 = N - 2
  degrees of freedom. A stock with zero pooled variance contributes 0 to C(t).
* Stocks with any NaN price (or non-finite return) in the window are dropped.
  If fewer than 50 stocks remain, the strategy returns None (no change).
* If the window is too short for any candidate (N < 120), there is no break.
* Ties in C(t) go to the earliest t. Decile size = max(5, floor(M / 10))
  stocks per side; ties in forecasts are broken by ticker (stable sort on
  alphabetically ordered tickers).
* The engine's forced first decision is not a month-end; the same rule is
  applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRIM = 60
THRESHOLD = 1.5
MIN_STOCKS = 50
MIN_PER_SIDE = 5
SIDE_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices.dropna(axis=1, how="any")
        px = px.reindex(columns=sorted(px.columns))
        rets = px.pct_change().iloc[1:]
        if rets.shape[0] < 2:
            return None
        rets = rets.loc[:, np.isfinite(rets.to_numpy(dtype=float)).all(axis=0)]
        if rets.shape[1] < MIN_STOCKS:
            return None

        r = rets.to_numpy(dtype=float)
        n_days, n_stocks = r.shape
        forecast = r.mean(axis=0)

        if n_days - TRIM >= TRIM:
            zero = np.zeros((1, n_stocks))
            c1 = np.vstack([zero, np.cumsum(r, axis=0)])
            c2 = np.vstack([zero, np.cumsum(r * r, axis=0)])
            ts = np.arange(TRIM, n_days - TRIM + 1)
            n1 = ts.astype(float)[:, None]
            n2 = (n_days - ts).astype(float)[:, None]
            s1, q1 = c1[ts], c2[ts]
            s2, q2 = c1[n_days] - s1, c2[n_days] - q1
            m1, m2 = s1 / n1, s2 / n2
            ss1 = np.clip(q1 - s1 * m1, 0.0, None)
            ss2 = np.clip(q2 - s2 * m2, 0.0, None)
            pooled = (ss1 + ss2) / (n_days - 2)
            denom = pooled * (1.0 / n1 + 1.0 / n2)
            with np.errstate(divide="ignore", invalid="ignore"):
                t2 = np.where(denom > 0.0, (m1 - m2) ** 2 / denom, 0.0)
            t2 = np.where(np.isfinite(t2), t2, 0.0)
            c_t = t2.mean(axis=1)
            k = int(np.argmax(c_t))
            if c_t[k] > THRESHOLD:
                forecast = m2[k]

        fc = pd.Series(forecast, index=rets.columns)
        fc = fc[np.isfinite(fc.to_numpy())]
        if len(fc) < MIN_STOCKS:
            return None
        ranked = fc.sort_values(kind="mergesort")
        n_side = max(MIN_PER_SIDE, len(ranked) // 10)
        shorts = ranked.index[:n_side]
        longs = ranked.index[-n_side:]

        w = {str(t): SIDE_GROSS / n_side for t in longs}
        w.update({str(t): -SIDE_GROSS / n_side for t in shorts})
        return {t: float(v) for t, v in w.items()}
