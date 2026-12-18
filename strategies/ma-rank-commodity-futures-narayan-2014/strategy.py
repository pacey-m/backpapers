"""Moving-average momentum ranking in commodity futures (long best 5, short worst 1).

Paper: Narayan, P. K., Ahmed, H. J. A. and Narayan, S. (2015), "Do Momentum-Based
Trading Strategies Work in the Commodity Futures Markets?", Journal of Futures
Markets 35(9), 868-891. doi:10.1002/fut.21685

Rules (meta.json "rules"):
1. Universe: the 23 listed commodity futures (front contract, back-adjusted returns).
2. Each Friday (last session of the week), for each commodity compute the daily
   log return series from the adjusted prices.
3. Signal: for each commodity, average the sign of (short MA - long MA) over a
   grid of moving-average rules: short windows {1, 5, 10} sessions and long
   windows {20, 50, 100, 200} sessions, using simple moving averages of adjusted
   closes. Signal = mean of these 12 signs, in [-1, 1]. Ties broken by
   60-session return.
4. Rank commodities by signal from best to worst (higher = better).
5. Long the top 5 commodities with equal weight 0.15 each (total long 0.75).
6. Short the single worst-ranked commodity with weight -0.25.
7. Total gross exposure is 1.0; weights are notional fractions of NAV; no cash
   interest.
8. Hold until the next weekly rebalance; skip a commodity with fewer than 201
   sessions of history.

Implementation notes
* rebalance = "W": the engine calls weights on the last session of each week
  (the forced first decision may fall on another weekday).
* A 1-session "moving average" is the latest close. Each MA uses the most recent
  N closes ending at the decision date. sign(0) = 0.
* The signal is ranked as the integer sum of the 12 signs (equal to 12 x the
  mean), so ties are exact. Ties are broken by the 60-session return, the sum
  of the last 60 daily log returns, i.e. log(P_t / P_{t-60}); back-adjusted
  futures prices are scaled multiplicatively here and stay positive. Any
  remaining tie is broken by ticker name, for determinism.
* Commodities with fewer than 201 non-missing closes in the window are skipped.
  If fewer than 6 commodities are eligible (so the long and short legs would
  overlap), the strategy holds nothing (simplest reading).
* lookback = 260 sessions, enough for the 201-session history requirement.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOWS = (1, 5, 10)
LONG_WINDOWS = (20, 50, 100, 200)
TIE_RETURN_WINDOW = 60
MIN_HISTORY = 201
N_LONG = 5
LONG_WEIGHT = 0.15
SHORT_WEIGHT = -0.25


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rows = []
        for ticker in self.universe:
            if ticker not in prices.columns:
                continue
            p = prices[ticker].dropna()
            if len(p) < MIN_HISTORY or not bool((p > 0).all()):
                continue
            values = p.to_numpy(dtype=float)
            score = 0
            for s in SHORT_WINDOWS:
                short_ma = values[-s:].mean()
                for l in LONG_WINDOWS:
                    long_ma = values[-l:].mean()
                    score += int(np.sign(short_ma - long_ma))
            log_ret = np.diff(np.log(values))
            ret60 = float(log_ret[-TIE_RETURN_WINDOW:].sum())
            if not np.isfinite(ret60):
                continue
            rows.append({"ticker": ticker, "score": score, "ret60": ret60})

        if len(rows) < N_LONG + 1:
            return {}

        ranked = pd.DataFrame(rows).sort_values(
            ["score", "ret60", "ticker"], ascending=[False, False, True]
        )
        order = list(ranked["ticker"])
        result: dict[str, float] = {t: LONG_WEIGHT for t in order[:N_LONG]}
        result[order[-1]] = SHORT_WEIGHT
        return result
