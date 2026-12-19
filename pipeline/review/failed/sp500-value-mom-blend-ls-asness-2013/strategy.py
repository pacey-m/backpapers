"""S&P 500 value-momentum rank blend, long-short (long-term reversal as value).

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", Journal of Finance 68(3), 929-985. doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date, using adjusted
   daily closes. Drop stocks lacking the history needed.
2. Momentum signal: the return from 252 sessions ago to 21 sessions ago (12-1
   months, skipping the latest month). Higher is better.
3. Value proxy (long-term reversal): the return from about 650 sessions ago to
   126 sessions ago, i.e. the past roughly 2.5 years excluding the latest 6
   months. Lower is better, so use its negative as the score. Because the
   history window is about 700 sessions, use whatever lookback of up to 650
   sessions is available, requiring at least 600 sessions of data.
4. At each month-end, cross-sectionally rank the stocks on each signal
   (percentile ranks 0 to 1), then average the two ranks with equal 50/50
   weights to get the composite score.
5. Go long the top decile by composite score, equal-weighted, with total long
   weight 1.0. Go short the bottom decile, equal-weighted, with total short
   weight -1.0. Gross exposure is 2, net is 0.
6. Rebalance monthly at the last session of the month; the trade executes at
   the next close. Stocks that leave the index are dropped at the next
   rebalance.

Implementation notes
* Positions in the closes window: t is row -1, so momentum = p[-22] / p[-253] - 1
  and reversal = p[-127] / p[start] - 1, where start is row -651 (650 sessions
  ago) when the stock has 651 trailing priced rows, otherwise its earliest
  priced row of the unbroken trailing run. A stock needs at least 600 trailing
  priced rows (no NaN in that run); others are dropped.
* lookback = 651 rows. The S&P 500 price history starts in 2016, so the first
  decisions with enough history arrive in 2018; the engine's late-start rule
  moves the report start accordingly.
* Percentile ranks use pandas rank(pct=True) (average method for ties).
  Decile size = max(1, floor(n / 10)) of the eligible stocks. Ties in the
  composite score are broken by ticker so the selection is deterministic.
* The engine's forced first decision is not a month-end; the same rules are
  applied there with the latest close as t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_START = 253      # row -253 = 252 sessions ago
MOM_END = 22         # row -22  = 21 sessions ago
REV_START_MAX = 651  # row -651 = 650 sessions ago
REV_END = 127        # row -127 = 126 sessions ago
MIN_HISTORY = 600    # minimum trailing priced sessions
DECILE = 0.10
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = REV_START_MAX

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n_rows = len(prices)
        if n_rows < MIN_HISTORY or prices.shape[1] == 0:
            return {}

        arr = prices.to_numpy(dtype=float)
        valid = np.isfinite(arr) & (arr > 0.0)
        # Length of the unbroken run of priced rows ending at t, per stock.
        trailing = np.cumprod(valid[::-1], axis=0).sum(axis=0)
        eligible = trailing >= MIN_HISTORY
        if not eligible.any():
            return {}

        cols = np.flatnonzero(eligible)
        span = np.minimum(trailing[cols], REV_START_MAX)
        start_rows = n_rows - span
        p_start = arr[start_rows, cols]

        mom = arr[n_rows - MOM_END, cols] / arr[n_rows - MOM_START, cols] - 1.0
        rev = arr[n_rows - REV_END, cols] / p_start - 1.0

        tickers = prices.columns[cols]
        signals = pd.DataFrame(
            {"ticker": tickers.astype(str), "mom": mom, "neg_rev": -rev},
            index=tickers,
        )
        signals = signals[np.isfinite(signals["mom"]) & np.isfinite(signals["neg_rev"])]
        n = len(signals)
        if n < 2:
            return {}

        score = 0.5 * signals["mom"].rank(pct=True) + 0.5 * signals["neg_rev"].rank(pct=True)
        ranked = signals.assign(score=score)
        k = max(1, int(np.floor(n * DECILE)))

        longs = ranked.sort_values(["score", "ticker"], ascending=[False, True]).index[:k]
        shorts = ranked.sort_values(["score", "ticker"], ascending=[True, True]).index[:k]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = float(LEG_WEIGHT / k)
        for t in shorts:
            out[t] = float(-LEG_WEIGHT / k)
        return out
