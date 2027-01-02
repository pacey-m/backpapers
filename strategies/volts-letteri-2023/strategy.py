"""VolTS: lead-stock trend signals from volatility clusters and Granger causality.

Paper: Letteri, I. (2023), "VolTS: A Volatility-based Trading System to forecast
Stock Markets Trend using Statistics and Machine Learning", arXiv:2307.13422.
https://arxiv.org/abs/2307.13422

Rules (meta.json "rules"):
1. Use three fixed leader-to-target pairs, each with one third of NAV: AMZN leads
   META, META leads QCOM, and MU leads QCOM. The pairs stay the same for the
   whole backtest; clustering and Granger tests are not re-run.
2. At each session close, compute for each leader (AMZN, META, MU) the simple
   moving average of its last 5 daily closes, including that day's close (the
   window length and the simple average are our choice).
3. For each pair, if the leader's close is at or above its moving average, the
   pair is long its target with one third of NAV; otherwise it is short its
   target with one third of NAV.
4. Add the pairs by target: META has weight +1/3 or -1/3 from the AMZN signal.
   QCOM has the sum of the META and MU signals, so +2/3, 0 or -2/3. AMZN and MU
   are never traded (weight 0). There are no stops or other filters.
5. Check the signals every session. Send new target weights only when at least
   one of the three signals differs from the previous session (or on the first
   decision); otherwise hold the positions unchanged.

Implementation notes
* The previous session's signals are recomputed from the price history, so no
  state is kept between calls.
* META's weight is never zero once set, so not holding META identifies the first
  decision.
* A signal change resets all targets to their rule weights; otherwise the
  positions drift with prices (None = no trade).
* If a leader lacks the 6 closes needed for today's and the previous session's
  signals, nothing is held.
* lookback = 10 sessions (6 closes are needed).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 5
PAIRS = (("AMZN", "META"), ("META", "QCOM"), ("MU", "QCOM"))  # (leader, target)
LEADERS = ["AMZN", "META", "MU"]


def _signals(closes: pd.DataFrame) -> dict[str, int]:
    """+1 if a leader's last close is at or above its moving average, else -1."""
    window = closes.iloc[-SMA_DAYS:]
    last = window.iloc[-1]
    average = window.mean()
    return {leader: (1 if last[leader] >= average[leader] else -1) for leader in LEADERS}


class Strategy(BaseStrategy):
    universe = ["AMZN", "META", "MU", "QCOM"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[LEADERS].iloc[-(SMA_DAYS + 1):]
        if len(closes) < SMA_DAYS + 1 or closes.isna().to_numpy().any():
            return {}

        today = _signals(closes)
        if "META" in ctx.holdings and today == _signals(closes.iloc[:-1]):
            return None

        # Count the pairs per target in whole units, so opposite QCOM signals net to exactly 0.
        units = {ticker: 0 for ticker in self.universe}
        for leader, target in PAIRS:
            units[target] += today[leader]
        return {ticker: units[ticker] / len(PAIRS) for ticker in self.universe}
