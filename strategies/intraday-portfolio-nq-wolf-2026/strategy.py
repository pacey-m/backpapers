"""Intraday Nasdaq-100 first-hour momentum (proxy for an undisclosed day-trading portfolio).

Paper: Wolf, L. (2026), "Can Day Trading be Profitable?", SSRN working paper.
doi:10.2139/ssrn.7799867. The paper's own rules are undisclosed; this is a
generic intraday momentum rule used as a stand-in (see meta.replication).

Rules (meta.json "rules"):
1. Decision times: 10:30 US Eastern and 'close-1', using 1-minute data
   aggregated as needed. Each order fills one minute later.
2. At 10:30, compute r = (close of the 10:30 bar) / (open of the 09:30 bar of
   the same day) - 1.
3. If r > +0.10%, target weight in QQQ is +1.0. If r < -0.10%, target weight
   is -1.0. Otherwise the target is 0.
4. At close-1, set the target weight to 0 so the position is closed and
   nothing is held overnight.
5. No other decisions are made during the day. Expected to be flat overnight
   every day and flat intraday on days with |r| <= 0.10%.

Implementation notes
* Bars are 1-minute bars indexed by their END time. The "09:30 bar" is the
  session's first minute (09:30-09:31, ending 09:31), and its open is the
  opening price. The "10:30 bar" is read as the last bar completed at the 10:30
  decision, the minute ending 10:30, so its close is the price at 10:30.
* If today's 09:30 bar or the 10:30 bar is missing, or a price is missing or
  not positive, the 10:30 target is 0 (flat).
* At close-1 the strategy returns {} (flat) when something is held, and None
  when it is already flat, so no order is sent.
* lookback = 120 one-minute bars, which always covers 09:30 to 10:30 of the
  current session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
THRESHOLD = 0.001  # 0.10%
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = ["10:30", "close-1"]
    bar = "1Min"
    fields = ["open", "close"]
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        now = pd.Timestamp(ctx.time)
        if not (now.hour == 10 and now.minute == 30):
            # close-1: be flat overnight.
            if ctx.holdings:
                return {}
            return None
        return {TICKER: self._first_hour_target(prices, now)}

    def _first_hour_target(self, prices: pd.DataFrame, now: pd.Timestamp) -> float:
        if len(prices) == 0:
            return 0.0
        idx = prices.index
        today = now.date()
        mask = [ts.date() == today for ts in idx]
        today_idx = idx[mask]
        if len(today_idx) == 0:
            return 0.0
        first, last = today_idx[0], today_idx[-1]
        if not (first.hour == 9 and first.minute == 31):
            return 0.0
        if not (last.hour == 10 and last.minute == 30):
            return 0.0
        open_0930 = float(prices["open"][TICKER].loc[first])
        close_1030 = float(prices["close"][TICKER].loc[last])
        if not (open_0930 > 0.0) or not (close_1030 > 0.0):
            return 0.0  # also catches NaN
        r = close_1030 / open_0930 - 1.0
        if r > THRESHOLD:
            return WEIGHT
        if r < -THRESHOLD:
            return -WEIGHT
        return 0.0
