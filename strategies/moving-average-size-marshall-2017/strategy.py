"""50-day moving average rule on US size segments.

Paper: Marshall, B. R., Nguyen, N. H. and Visaltanachoti, N. (2017), "Time series
momentum and moving average trading rules", Quantitative Finance 17(3).
doi:10.1080/14697688.2016.1205209

Rules (meta.json "rules"):
1. Five ETFs stand for the paper's size quintiles, from smallest to largest:
   IWC, IWM, IJH, IWR and SPY.
2. Each of the five has its own fixed slice of 20% of NAV (our choice of how to
   combine portfolios that the paper reports one by one).
3. On every NYSE session, compute for each equity ETF the simple average of its
   last 50 daily adjusted closes, including that day's close.
4. If the ETF's close is strictly above its 50-day average, that is a buy signal:
   hold its 20% slice in that ETF.
5. Without a buy signal (close at or below the average), hold that 20% slice in
   BIL, the Treasury bill ETF. Nothing is sold short. Each segment is expected to
   be out of equities about 40% of the time.
6. An equity position is kept for as long as the close stays above the average and
   moves to BIL when it no longer is. There is no minimum holding period, band,
   stop, other filter or volatility scaling.

Implementation notes
* BIL gets no moving-average signal. Its weight is 20% for each equity ETF without
  a buy signal, so the weights always sum to 1.
* An equity ETF with fewer than 50 valid closes, or no close on the decision date,
  has no buy signal.
* With nothing held (the first decision) the weights are set from the current
  signals. Afterwards the result is None ("no change") unless some equity ETF's
  signal differs from the previous session's; then the full target vector is
  returned, which also brings the other slices back to 20%. Slices are never
  renormalised across the ETFs that have a signal.
* lookback = 51 sessions: 50 for today's average and one more for the previous
  session's signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = ["IWC", "IWM", "IJH", "IWR", "SPY"]
CASH = "BIL"
SMA_DAYS = 50
SLICE = 0.20


def _buy_signal(closes: pd.Series) -> bool:
    """True if the last close is strictly above the average of the latest 50 closes."""
    valid = closes.dropna()
    if len(valid) < SMA_DAYS or pd.isna(closes.iloc[-1]):
        return False
    return bool(closes.iloc[-1] > valid.iloc[-SMA_DAYS:].mean())


class Strategy(BaseStrategy):
    universe = ["IWC", "IWM", "IJH", "IWR", "SPY", "BIL"]
    rebalance = "D"
    lookback = SMA_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        signals = {t: _buy_signal(prices[t]) for t in EQUITY}

        if ctx.holdings:
            previous = prices.iloc[:-1]
            if all(signals[t] == _buy_signal(previous[t]) for t in EQUITY):
                return None

        target = {t: (SLICE if signals[t] else 0.0) for t in EQUITY}
        target[CASH] = SLICE * sum(1 for t in EQUITY if not signals[t])
        return target
