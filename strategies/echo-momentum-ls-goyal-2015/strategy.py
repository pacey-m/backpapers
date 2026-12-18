"""Echo momentum: long-short on returns from months -12 to -7.

Paper: Goyal, A. and Wahal, S. (2015), "Is Momentum an Echo?", Journal of
Financial and Quantitative Analysis. doi:10.1017/s0022109015000575

Rules (meta.json "rules"):
1. Universe: the point-in-time S&P 500 members on each decision date.
   Decisions are made on the last session of each month.
2. For each stock with a full price history, compute the echo signal as
   P(t-126 sessions) / P(t-252 sessions) - 1, where t is the decision session.
   This approximates the cumulative return over months -12 to -7 relative to
   the holding month, skipping the latest six months.
3. Rank stocks by the signal. Go long the top decile with equal weights summing
   to +0.5 and short the bottom decile with equal weights summing to -0.5.
   Gross exposure is 1.0 and net exposure is about 0.
4. Hold until the next month-end, then re-form the portfolio. Stocks with
   missing data are excluded.

Implementation notes
* P(t-k sessions) is ``prices.iloc[-1 - k]``: the decision session is the last
  row, so 253 rows are needed. lookback = 260 leaves a small margin.
* "Full price history" is read as in the extraction notes: the stock has a
  finite, positive price 126 and 252 sessions back (and a price on t, which
  every column of ``prices`` has on the decision date). Other stocks are
  excluded.
* Decile size is floor(n / 10), at least 1, where n is the number of valid
  stocks. With fewer than 2 valid stocks the portfolio is empty (all cash).
* Ties in the signal are broken by ticker (alphabetical) so the result is
  deterministic.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; the same rule is applied there with that session as t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 126       # sessions back for the end of the formation window
FORMATION = 252  # sessions back for the start of the formation window
SIDE_WEIGHT = 0.5
DECILE = 10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        p_now = prices.iloc[-1]
        p_mid = prices.iloc[-1 - SKIP]
        p_old = prices.iloc[-1 - FORMATION]

        valid = (
            np.isfinite(p_now) & (p_now > 0)
            & np.isfinite(p_mid) & (p_mid > 0)
            & np.isfinite(p_old) & (p_old > 0)
        )
        signal = (p_mid[valid] / p_old[valid] - 1.0)
        signal = signal[np.isfinite(signal)]

        n = len(signal)
        if n < 2:
            return {}
        k = max(n // DECILE, 1)

        df = pd.DataFrame({"ticker": [str(t) for t in signal.index],
                           "signal": signal.to_numpy(dtype=float)})
        longs = df.sort_values(["signal", "ticker"], ascending=[False, True]).head(k)
        shorts = df.sort_values(["signal", "ticker"], ascending=[True, True]).head(k)

        w_long = SIDE_WEIGHT / k
        w_short = -SIDE_WEIGHT / k
        out: dict[str, float] = {t: float(w_long) for t in longs["ticker"]}
        for t in shorts["ticker"]:
            out[t] = float(w_short)
        return out
