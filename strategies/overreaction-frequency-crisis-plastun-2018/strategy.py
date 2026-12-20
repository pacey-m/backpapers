"""Overreaction frequency as a crisis signal (SPY/TLT rotation).

Paper: Plastun, A., Makarenko, I., Khomutenko, L., Belinska, Y. V. and
Domashenko, M. D. (2018), "Exploring frequency of price overreactions in the
Ukrainian stock market", Investment Management and Financial Innovations 15(3).
doi:10.21511/imfi.15(3).2018.13

Rules (meta.json "rules"):
1. Use daily adjusted closes of SPY and TLT. Compute SPY daily simple returns.
2. For each of the last 21 sessions t, define an overreaction if
   |r_t - m| > 2*s, where m and s are the mean and standard deviation of SPY
   daily returns over the 250 sessions ending the day before t.
3. Frequency F = number of overreactions in the last 21 sessions.
4. Decide on the last session of each week. If F >= 3, the regime is crisis:
   hold 100% TLT. Otherwise hold 100% SPY.
5. Weights are never negative, and there is no leverage. Expected time in the
   crisis regime is roughly 15-25%.

Implementation notes
* The last 21 sessions include the decision date itself.
* m and s for session t use the 250 returns r_{t-250} .. r_{t-1} (t excluded).
  s is the sample standard deviation (ddof=1, the pandas default).
* The signal needs 21 + 250 = 271 returns, i.e. 272 closes. If that much SPY
  history is not available, the strategy holds nothing (all cash).
* lookback = 300 sessions leaves a margin above the 272 closes needed.
* The weekly decision always returns the full target (100% in one ETF), which
  also covers the engine's forced first decision that is not a week-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

COUNT_WINDOW = 21
STATS_WINDOW = 250
SIGMA_MULT = 2.0
TRIGGER = 3


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT"]
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ret = prices["SPY"].pct_change()
        if int(ret.notna().sum()) < COUNT_WINDOW + STATS_WINDOW:
            return {}

        mean = ret.rolling(STATS_WINDOW).mean().shift(1)
        std = ret.rolling(STATS_WINDOW).std().shift(1)

        r = ret.iloc[-COUNT_WINDOW:]
        m = mean.iloc[-COUNT_WINDOW:]
        s = std.iloc[-COUNT_WINDOW:]
        if r.isna().any() or m.isna().any() or s.isna().any():
            return {}

        overreactions = (r - m).abs() > SIGMA_MULT * s
        freq = int(overreactions.sum())

        if freq >= TRIGGER:
            return {"SPY": 0.0, "TLT": 1.0}
        return {"SPY": 1.0, "TLT": 0.0}
