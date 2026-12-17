"""SPY intraday volatility-stress trigger, long Treasuries.

Paper: Jvarsheishvili, A. and Yildirim, C. (2026), "Is SPY an Intraday Tripwire?
Detecting Volatility Regime Shifts and Testing Their Cross-Market Reach",
Zenodo. doi:10.5281/zenodo.24512826

Rules (meta.json "rules"):
1. Decision time: 15:30 US Eastern each session, using 5-minute SPY bars. Each
   order fills one minute later.
2. Stress measure: sum of squared 5-minute SPY log returns from the 09:30 open
   to the 15:30 decision time today (the bar ending at 15:30 is included,
   overnight gap excluded). Call this RV_today.
3. Baseline: the median of the same measure (open to 15:30) over the previous
   60 sessions. Skip the day, staying flat, until 60 sessions of history exist.
4. Stress regime: RV_today divided by the baseline is greater than 2.0
   (variance at least doubled), and SPY's return from the open to 15:30 is
   also below 0.
5. If stressed, target weight is +1.0 TLT and 0 SPY. If not stressed, target
   weights are 0 for both (cash).
6. The position is re-evaluated at 15:30 on every session, so it is held
   overnight until the next 15:30 decision and extends if stress persists.
7. Expected to be in the market only on a small share of days, roughly 5-15%.
   Never short, gross exposure at most 1.

Implementation notes
* Bars are 5-minute bars with fields open and close. Within each day the first
  bar's log return is log(close / open) of the bar ending 09:35 (open to its
  close); later returns are log(close / previous close) of the same day, so the
  overnight gap is excluded. Only bars ending at or before 15:30 are used.
* A day counts as complete when it has a bar ending 09:35 and a bar ending
  15:30. Today must be complete, otherwise the strategy goes flat (extraction
  notes). Past days without a complete open-to-15:30 window (early closes) are
  left out of the baseline, so the baseline is the median over the previous 60
  complete sessions.
* The open-to-15:30 return is the 15:30 close over the open of the bar ending
  09:35.
* The engine skips a "15:30" decision on early-close days, so on those days no
  decision is made and any position is carried to the next 15:30 decision.
* SPY is a signal only; its weight is always 0. When the target equals the
  current state (already long TLT and still stressed, or flat and not
  stressed) the strategy returns None, so nothing is traded.
* lookback = 5200 bars (about 66 full sessions of 78 bars) covers the 60-session
  baseline plus today with room for early-close days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BASELINE_SESSIONS = 60
RATIO_THRESHOLD = 2.0
TLT_WEIGHT = 1.0
FIRST_BAR_END = pd.Timedelta(hours=9, minutes=35)
DECISION_BAR_END = pd.Timedelta(hours=15, minutes=30)


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT"]
    rebalance = "I"
    decision_times = ["15:30"]
    bar = "5Min"
    fields = ["open", "close"]
    lookback = 5200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        stressed = self._stressed(prices)
        held = ctx.holdings.get("TLT", 0.0) > 0.0
        if stressed == held and ctx.holdings.get("SPY", 0.0) == 0.0:
            return None
        return {"SPY": 0.0, "TLT": TLT_WEIGHT if stressed else 0.0}

    def _stressed(self, prices: pd.DataFrame) -> bool:
        spy = pd.DataFrame(
            {"open": prices["open"]["SPY"], "close": prices["close"]["SPY"]}
        ).dropna()
        if spy.empty:
            return False
        idx = spy.index
        tod = idx - idx.normalize()
        spy = spy[tod <= DECISION_BAR_END]
        if spy.empty:
            return False
        idx = spy.index
        day = idx.normalize()
        tod = idx - day

        first_of_day = pd.Series(day, index=idx) != pd.Series(day, index=idx).shift(1)
        prev_close = spy["close"].groupby(day).shift(1)
        base = prev_close.where(~first_of_day, spy["open"])
        ratio = spy["close"] / base
        if (ratio <= 0).any():
            return False
        r = np.log(ratio)

        rv = (r ** 2).groupby(day).sum()
        tod_s = pd.Series(tod, index=idx)
        first_end = tod_s.groupby(day).min()
        last_end = tod_s.groupby(day).max()
        complete = (first_end == FIRST_BAR_END) & (last_end == DECISION_BAR_END)
        day_open = spy["open"].groupby(day).first()
        day_close = spy["close"].groupby(day).last()

        today = day[-1]
        if not bool(complete.get(today, False)):
            return False

        history = rv[complete & (rv.index < today)]
        if len(history) < BASELINE_SESSIONS:
            return False
        baseline = float(history.iloc[-BASELINE_SESSIONS:].median())
        rv_today = float(rv[today])
        if not np.isfinite(baseline) or baseline <= 0.0 or not np.isfinite(rv_today):
            return False

        open_to_now = float(day_close[today]) / float(day_open[today]) - 1.0
        return rv_today / baseline > RATIO_THRESHOLD and open_to_now < 0.0
