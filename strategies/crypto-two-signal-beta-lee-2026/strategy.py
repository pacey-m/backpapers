"""Two-signal tactical beta on Bitcoin, Ether and Litecoin.

Paper: Lee, W. (2026), "Fund Manager Beta in Tactical Asset Allocation",
SocArXiv (OSF Preprints). doi:10.31235/osf.io/u8kps_v1

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD and LTC-USD on the crypto calendar (every UTC day
   is a session). The portfolio is split into three equal slices of 1/3 of NAV,
   one per coin.
2. Decide on the last calendar day of each month, using daily closes up to and
   including that day.
3. Return signal, per coin: the past-month return is the month-end close divided
   by the previous month-end close, minus 1. The return component is +1 if it is
   strictly positive and 0 otherwise.
4. Risk signal, per coin: compute daily simple returns. Short-term volatility is
   the sample standard deviation of the last 30 daily returns; long-term
   volatility is the sample standard deviation of the last 365 daily returns
   (which include those 30). The risk component is -1 if short-term volatility
   is strictly above long-term volatility and 0 otherwise.
5. The coin's exposure is the sum of the two components: +1, 0 or -1. There is
   no constant base exposure.
6. The target weight of each coin is its exposure times 1/3: long 1/3, zero, or
   short 1/3 of NAV. Unused capital stays in cash. Gross exposure is at most 1,
   and slices are not reallocated between coins.
7. A coin without the 366 daily closes needed for the risk signal gets zero
   weight.
8. Each slice is flat whenever the two signals cancel or are both off, which is
   expected to be a substantial part of the time, roughly half.

Implementation notes
* Each coin is evaluated separately on its own non-missing closes.
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the current month-end close.
  If the engine's forced initial decision is not a month-end, the latest close
  stands in for it, measured against the prior calendar month's last close.
* Both volatilities use ddof=1 and are not annualised, since they are only
  compared with each other.
* lookback = 366 days gives exactly the 365 daily returns of the long window.
* Rule 8 describes the expected behaviour and needs no code of its own.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 30
LONG_WINDOW = 365
MIN_CLOSES = LONG_WINDOW + 1
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "M"
    lookback = MIN_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: self._exposure(prices[t].dropna()) * SLICE for t in self.universe}

    @staticmethod
    def _exposure(close: pd.Series) -> int:
        """Sum of the return and risk components for one coin: +1, 0 or -1."""
        if len(close) < MIN_CLOSES:
            return 0

        month_end = close.groupby(close.index.to_period("M")).last()
        past_month = float(month_end.iloc[-1] / month_end.iloc[-2]) - 1.0
        return_part = 1 if past_month > 0.0 else 0

        daily = close.pct_change().iloc[-LONG_WINDOW:]
        short_vol = float(daily.iloc[-SHORT_WINDOW:].std(ddof=1))
        long_vol = float(daily.std(ddof=1))
        risk_part = -1 if short_vol > long_vol else 0

        return return_part + risk_part
