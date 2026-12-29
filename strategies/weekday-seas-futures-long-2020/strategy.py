"""Cross-sectional same-weekday seasonality in futures.

Paper: Long, H., Zaremba, A., Demir, E., Szczygielski, J. J. and Vasenin, M.
(2020), "Seasonality in the Cross-Section of Cryptocurrency Returns", Finance
Research Letters 35, 101566. doi:10.1016/j.frl.2020.101566

Rules (meta.json "rules"):
1. Universe: the 23 listed front-month futures. Daily returns are log returns
   between consecutive session closes of the back-adjusted series.
2. At the close of each session d, define the target day h as the second
   Monday-to-Friday weekday after d (Monday gives Wednesday, Thursday gives
   Monday, Friday gives Tuesday). The new position trades at the next session's
   close, so it earns the return of day h (our choice of timing, forced by the
   engine).
3. For each future, compute SEAS as the average of its daily log returns on the
   dates h-7, h-14, ..., h-140 calendar days, which are the same weekday over the
   previous 20 weeks. Dates with no session or no return are skipped, and a
   future needs at least 15 of the 20 returns (our choice).
4. Rank only futures with a valid SEAS. If fewer than 20 are valid, hold no
   positions.
5. Sort the valid futures on SEAS into quintiles. With N valid futures, the High
   group is the n highest and the Low group the n lowest, where n = N/5 rounded
   to the nearest integer (our choice), which is 5 when N is 23.
6. Go long each High future with weight +1/n and short each Low future with
   weight -1/n (100% long and 100% short notional). All other futures have zero
   weight. Rebalance every session.

Implementation notes
* h is computed from the decision date alone (two business days later, counting
  Monday to Friday, holidays not excluded). All dates h-7k are on or before d.
* A return is log(P_s / P_prev), with P_prev the previous available close of
  that future. It is treated as missing if either price is non-positive.
* Ties in SEAS are broken by the order of the universe list.
* A full target weight vector is returned every session.
* lookback = 120 sessions covers the 140 calendar days plus the previous close
  needed for the earliest return.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEEKDAYS_AHEAD = 2
WEEKS = 20
MIN_RETURNS = 15
MIN_VALID = 20
GROUPS = 5


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F",
        "ZN=F", "ZB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "D"
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = ctx.date.normalize() + pd.offsets.BDay(TARGET_WEEKDAYS_AHEAD)
        same_weekdays = pd.DatetimeIndex(
            [target - pd.Timedelta(days=7 * k) for k in range(1, WEEKS + 1)]
        )

        seas: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            positive = closes.where(closes > 0.0)
            returns = np.log(positive / positive.shift(1))
            sample = returns.reindex(same_weekdays).dropna()
            if len(sample) >= MIN_RETURNS:
                seas[ticker] = float(sample.mean())

        target_weights = {ticker: 0.0 for ticker in self.universe}
        if len(seas) < MIN_VALID:
            return target_weights

        # Stable sort: ties keep the universe order.
        ranked = sorted(seas, key=lambda ticker: -seas[ticker])
        size = int(round(len(ranked) / GROUPS))
        for ticker in ranked[:size]:
            target_weights[ticker] = 1.0 / size
        for ticker in ranked[-size:]:
            target_weights[ticker] = -1.0 / size
        return target_weights
