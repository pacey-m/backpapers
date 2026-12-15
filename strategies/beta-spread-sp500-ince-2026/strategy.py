"""Beta anomaly: long low-beta, short high-beta S&P 500 stocks.

Paper: Ince, B. and Schlag, C. (2026), "Persistent Mispricing and the Beta
Anomaly", SSRN working paper 7828261. doi:10.2139/ssrn.7828261

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the adjusted daily
   closes provided.
2. At each month-end, compute each stock's daily simple returns over the
   previous 252 sessions (require at least 200 valid observations; drop stocks
   with fewer).
3. Market proxy: the cross-sectional equal-weighted mean daily return of the
   current members each day.
4. Beta of each stock = covariance(stock return, market proxy return) /
   variance(market proxy return) over the window, shrunk toward 1:
   beta = 0.6*raw + 0.4*1.
5. Rank stocks by beta. Low group = lowest 20% by beta, high group = highest 20%.
6. Weights: long the low group, equal weight, total long weight 1.0; short the
   high group, equal weight, total short weight = 1.0 * (mean beta of low group /
   mean beta of high group), so the spread is beta-neutral. Gross exposure is
   then below 2.
7. All other stocks get weight 0. Weights are held until the next month-end
   rebalance.

Implementation notes
* The window is the last 253 closes (252 daily returns ending at the decision
  date). Returns are p_t / p_{t-1} - 1 with no forward filling; a missing price
  gives a missing return.
* The market proxy is the mean of the available returns of all columns of
  ``prices`` (the current members) on each day.
* Covariance and variance are computed pairwise on the days where both the stock
  and the proxy have a return (sample statistics, ddof = 1). A stock needs at
  least 200 such days (rule 2; this is used instead of the extraction note's
  "full window", since the rules take precedence).
* Group size = floor(20% of eligible stocks), at least 1. Ties in beta are
  broken by ticker so the sort is deterministic.
* Edge cases (not in the rules, kept minimal so weights stay valid): if the high
  group's mean beta is not positive the portfolio is flat; the short scale is
  clipped to [0, 1] (it is at most 1 whenever the high group's mean beta is
  positive, so this only matters if the low group's mean beta is negative),
  which keeps gross exposure at most 2.
* The engine's forced first decision is not a month-end; the same rules apply
  using the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIN_OBS = 200
SHRINK = 0.6
GROUP_FRACTION = 0.20
LONG_TOTAL = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):].astype(float)
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)

        market = rets.mean(axis=1, skipna=True)
        mask = rets.notna() & market.notna().to_numpy()[:, None]
        r = rets.where(mask)
        m = pd.DataFrame(
            np.repeat(market.to_numpy()[:, None], r.shape[1], axis=1),
            index=r.index, columns=r.columns,
        ).where(mask)

        n = mask.sum()
        r_dev = r - r.mean()
        m_dev = m - m.mean()
        cov = (r_dev * m_dev).sum() / (n - 1)
        var = (m_dev ** 2).sum() / (n - 1)

        eligible = (n >= MIN_OBS) & (var > 0)
        raw = (cov[eligible] / var[eligible]).replace([np.inf, -np.inf], np.nan).dropna()
        beta = SHRINK * raw + (1.0 - SHRINK)

        count = int(math.floor(len(beta) * GROUP_FRACTION))
        if count < 1 or len(beta) < 2 * count:
            return {}

        tickers = np.array(beta.index, dtype=str)
        order = np.lexsort((tickers, beta.to_numpy()))
        ranked = beta.iloc[order]
        low = ranked.iloc[:count]
        high = ranked.iloc[-count:]

        high_mean = float(high.mean())
        if not (high_mean > 0.0):
            return {}
        scale = min(max(float(low.mean()) / high_mean, 0.0), 1.0)

        out: dict[str, float] = {}
        long_w = LONG_TOTAL / count
        for t in low.index:
            out[str(t)] = float(long_w)
        short_w = -LONG_TOTAL * scale / count
        if short_w != 0.0:
            for t in high.index:
                out[str(t)] = float(short_w)
        return out
