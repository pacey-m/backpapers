"""Variance-ratio regime switch on Turkey (Adaptive Market Hypothesis).

Paper: Pinar, F. Zeliha (2019), "Adaptive Market Hypothesis", International
Journal of Economics and Business Administration. doi:10.35808/ijeba/333
(The paper tests market efficiency only. The trading rule below is the
library's own derivation; see meta.replication.)

Rules (meta.json "rules"):
1. Instrument: TUR only. Decide at the last session of each week.
2. Take daily log returns over the last 500 sessions (n = 500) and set q = 5.
3. Compute VR = Var(overlapping 5-day log returns) / (5 * Var(1-day log returns)).
4. Compute the Lo-MacKinlay homoskedastic
   z = (VR - 1) / sqrt(2*(2q-1)*(q-1)/(3*q*n)).
5. If z > 1.96 (trending regime): weight = +1 if the trailing 20-session
   return is positive, otherwise -1.
6. If z < -1.96 (mean-reverting regime): weight = -1 if the trailing 5-session
   return is positive, otherwise +1.
7. Otherwise (efficient regime) hold cash (weight 0).
8. Weights are +1, -1 or 0 in TUR, and cash earns nothing. The rule is
   expected to be in cash a substantial part of the time.

Implementation notes
* lookback = 501 closes give exactly 500 daily log returns. With fewer than
  501 closes, or any missing or non-positive price in the window, hold cash.
* Overlapping 5-day log returns are rolling 5-session sums of the daily log
  returns (496 values). Both variances use the sample variance (ddof=1).
* Trailing k-session return = close(t) / close(t-k) - 1. A return of exactly
  zero is "not positive": it gives -1 in the trending regime and +1 in the
  mean-reverting regime, as the rules' "otherwise" branches say.
* The target weight is sent at every weekly decision (rebalancing the TUR
  position back to exactly +1 or -1 of NAV), as the rules give a weight, not
  an entry/exit signal.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "TUR"
N_RETURNS = 500
Q = 5
Z_CRIT = 1.96
TREND_WINDOW = 20
REVERSAL_WINDOW = 5


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "W"
    lookback = N_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].iloc[-(N_RETURNS + 1):]
        if len(close) < N_RETURNS + 1 or close.isna().any() or (close <= 0).any():
            return {TICKER: 0.0}

        log_ret = np.log(close).diff().iloc[1:]
        var_1 = float(log_ret.var(ddof=1))
        var_q = float(log_ret.rolling(Q).sum().dropna().var(ddof=1))
        if not (var_1 > 0.0) or not math.isfinite(var_q):
            return {TICKER: 0.0}

        vr = var_q / (Q * var_1)
        se = math.sqrt(2.0 * (2 * Q - 1) * (Q - 1) / (3.0 * Q * N_RETURNS))
        z = (vr - 1.0) / se

        last = float(close.iloc[-1])
        if z > Z_CRIT:
            trend_ret = last / float(close.iloc[-(TREND_WINDOW + 1)]) - 1.0
            return {TICKER: 1.0 if trend_ret > 0.0 else -1.0}
        if z < -Z_CRIT:
            rev_ret = last / float(close.iloc[-(REVERSAL_WINDOW + 1)]) - 1.0
            return {TICKER: -1.0 if rev_ret > 0.0 else 1.0}
        return {TICKER: 0.0}
