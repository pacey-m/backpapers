"""Short-horizon low-momentum continuation long-short (S&P 500).

Paper: Chakrabarty, B., Moulton, P. C. and Trzcinka, C. A. (2017), "The
Performance of Short-Term Institutional Trades", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109017000400

The paper proposes no trading rule. This is a price-based proxy for its finding
that short-term institutional buys of low-momentum stocks lose money.

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decision on the last session of each month.
3. Signal for each stock: return from the close 63 sessions ago to the close
   21 sessions ago (a 3-month return that skips the most recent month). Drop
   stocks with missing data.
4. Rank stocks by the signal. Go long the top 20% (equal weight, total long
   weight +1.0) and short the bottom 20% (equal weight, total short weight -1.0).
5. Gross exposure is 2.0 and net exposure is about 0. Hold until the next
   month-end rebalance, then recompute.

Implementation notes
* The decision date's close is the last row (0 sessions ago). The close 21
  sessions ago is therefore prices.iloc[-22] and the close 63 sessions ago is
  prices.iloc[-64].
* A stock needs 64 sessions of history: all of the last 64 closes must be
  present and positive. Stocks without them are dropped ("missing data").
* Quintile size is n = floor(N * 0.2) with a minimum of 1, where N is the number
  of stocks with a valid signal. If N < 2 the portfolio is flat.
* Ties are broken by ticker: alphabetically first wins for the long leg, and
  alphabetically first is picked for the short leg among equal signals.
* Each leg's total is (1 - 1e-12) instead of exactly 1, so that floating-point
  summation can never push gross exposure above the engine's 2.0 limit. This
  makes no economic difference.
* The engine's forced first decision is not a month-end. The same rule is
  applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_START = 63   # sessions ago: start of the formation window
SKIP = 21              # sessions ago: end of the formation window
MIN_HISTORY = FORMATION_START + 1
QUANTILE = 0.20
LEG_TOTAL = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_HISTORY:
            return {}
        window = prices.iloc[-MIN_HISTORY:]
        valid = window.notna().all() & (window > 0).all()
        cols = [c for c in window.columns if bool(valid[c])]
        if len(cols) < 2:
            return {}

        start = window[cols].iloc[-(FORMATION_START + 1)]
        end = window[cols].iloc[-(SKIP + 1)]
        signal = (end / start - 1.0).astype(float)

        ranked = pd.DataFrame({"ticker": [str(c) for c in cols],
                               "signal": signal.to_numpy()})
        ranked = ranked[ranked["signal"].map(math.isfinite)]
        n_valid = len(ranked)
        if n_valid < 2:
            return {}
        n = max(1, int(math.floor(n_valid * QUANTILE)))

        longs = ranked.sort_values(["signal", "ticker"], ascending=[False, True],
                                   kind="mergesort")["ticker"].iloc[:n].tolist()
        shorts = ranked.sort_values(["signal", "ticker"], ascending=[True, True],
                                    kind="mergesort")["ticker"].iloc[:n].tolist()

        w = LEG_TOTAL / n
        out: dict[str, float] = {t: float(w) for t in longs}
        for t in shorts:
            out[t] = float(-w)
        return out
