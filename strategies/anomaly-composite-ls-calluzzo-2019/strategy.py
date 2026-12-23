"""Price-based anomaly composite long-short (institutional arbitrage proxy).

Paper: Calluzzo, P., Moneta, F. and Topaloglu, S. (2019), "When Anomalies Are
Publicized Broadly, Do Institutions Trade Accordingly?", Management Science.
doi:10.1287/mnsc.2018.3066

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time, as supplied
   by the engine).
2. Rebalance on the last session of each month.
3. Signal 1 (momentum): for each stock, the total return from the close 252
   sessions ago to the close 21 sessions ago (12-1 momentum). Drop stocks
   without 253 sessions of history.
4. Signal 2 (low volatility): the standard deviation of daily returns over the
   last 252 sessions, with the sign flipped so that lower volatility scores
   higher.
5. Cross-sectionally rank each signal into percentiles (0 to 1) among eligible
   stocks. The composite score is the average of the two percentile ranks.
6. Long the top 20% of stocks by composite score, equal weight, summing to
   +1.0. Short the bottom 20%, equal weight, summing to -1.0. All other stocks
   get weight 0.
7. Hold until the next month-end rebalance. Gross exposure is 2.0 and net
   exposure is about 0.

Implementation notes
* Eligible stocks have a price on every one of the last 253 sessions (the
  decision date included). With t = the last row, "the close 252 sessions ago"
  is row -253 and "the close 21 sessions ago" is row -22.
* Volatility is the sample standard deviation (ddof=1) of the 252 daily returns
  formed from the last 253 closes.
* Percentile rank = (rank - 1) / (n - 1), average rank for ties, so it spans
  exactly 0 to 1.
* Each leg holds floor(20% of eligible stocks). Ties in the composite score are
  broken by ticker (alphabetical) so the result is deterministic.
* Extraction note: if fewer than 50 stocks are eligible the month is skipped:
  the strategy returns None (no trade; the engine still sells any holdings that
  left the index). With the S&P 500 this should not happen in practice.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_START = 252      # sessions ago: start of the momentum window
MOM_SKIP = 21        # sessions ago: end of the momentum window
VOL_WINDOW = 252     # daily returns in the volatility estimate
HISTORY = 253        # closes needed per stock
QUANTILE = 0.20
MIN_ELIGIBLE = 50


def _pct_rank(s: pd.Series) -> pd.Series:
    n = len(s)
    return (s.rank(method="average") - 1.0) / (n - 1.0)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < HISTORY:
            return None
        window = prices.iloc[-HISTORY:]
        eligible = window.columns[window.notna().all(axis=0).to_numpy()]
        if len(eligible) < MIN_ELIGIBLE:
            return None
        window = window[eligible]

        momentum = window.iloc[-(MOM_SKIP + 1)] / window.iloc[-(MOM_START + 1)] - 1.0
        rets = window.pct_change(fill_method=None).iloc[-VOL_WINDOW:]
        low_vol = -rets.std(ddof=1)

        signals = pd.DataFrame({"mom": momentum, "vol": low_vol}).replace(
            [float("inf"), float("-inf")], float("nan")
        ).dropna()
        n = len(signals)
        if n < MIN_ELIGIBLE:
            return None

        composite = (_pct_rank(signals["mom"]) + _pct_rank(signals["vol"])) / 2.0
        k = int(math.floor(QUANTILE * n))
        if k < 1:
            return None

        items = [(float(v), str(t)) for t, v in composite.items()]
        longs = [t for _, t in sorted(items, key=lambda x: (-x[0], x[1]))[:k]]
        shorts = [t for _, t in sorted(items, key=lambda x: (x[0], x[1]))[:k]]

        w = 1.0 / k
        out: dict[str, float] = {t: w for t in longs}
        out.update({t: -w for t in shorts})
        return out
