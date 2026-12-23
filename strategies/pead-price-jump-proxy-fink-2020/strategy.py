"""Post-earnings drift proxy: announcement-jump continuation in S&P 500 stocks.

Paper: Fink, J. (2020), "A review of the Post-Earnings-Announcement Drift",
Journal of Behavioral and Experimental Finance. doi:10.1016/j.jbef.2020.100446
(The paper is a review; the rules below are a price-only proxy, see meta.json.)

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide on the last session
   of each month.
2. Compute each stock's daily simple return and subtract the cross-sectional
   mean daily return of all members that day. This is the excess return.
3. For each stock, estimate the standard deviation of its daily excess return
   over the last 250 sessions, excluding the most recent 42 sessions. Require
   at least 200 valid observations.
4. Within the last 42 sessions (about two months), find the day with the
   largest absolute excess return. Count it as a jump event only if that
   absolute value is at least 3 times the stock's standard deviation.
5. The jump signal is the sum of excess returns over that day and the following
   day (2 sessions, or 1 if the jump is on the last session). Stocks with no
   jump event get no signal.
6. Among stocks with a jump event, rank by the signal. Long the top 20% (at
   least 10 stocks if available) equally weighted, with total long weight 0.5.
7. Short the bottom 20% of the same ranked set equally weighted, with total
   short weight 0.5.
8. If fewer than 20 stocks have events, hold no positions (all cash).
9. Rebalance monthly to the new targets.

Implementation notes
* The cross-sectional mean each day is taken over the decision date's index
  members (the columns of ``prices``) that have a valid return that day; stocks
  that left the index before the decision date are not in ``prices`` and so are
  not part of the mean.
* Returns are computed without filling gaps (a NaN price gives a NaN return).
* "Drop stocks with missing data in the windows": a stock needs a valid excess
  return on every one of the last 42 sessions and at least 200 valid excess
  returns in the 250-session estimation window (sample std, ddof=1), and a
  positive standard deviation.
* 20% of the event set is rounded down, with a floor of 10 stocks per side
  (with at least 20 events the two sides never overlap). Ties in the signal are
  broken by ticker. If the largest absolute excess return occurs on several
  days, the earliest one is used.
* lookback = 300 sessions: 292 daily returns (250 estimation + 42 recent) need
  293 closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RECENT = 42
EST_WINDOW = 250
MIN_OBS = 200
JUMP_SIGMA = 3.0
TAIL_FRAC = 0.20
MIN_PER_SIDE = 10
MIN_EVENTS = 20
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices.astype(float)
        rets = (px / px.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)
        if len(rets) < RECENT + MIN_OBS:
            return {}
        excess = rets.sub(rets.mean(axis=1), axis=0)

        est = excess.iloc[-(RECENT + EST_WINDOW):-RECENT]
        recent = excess.iloc[-RECENT:]
        sd = est.std()
        ok = (est.count() >= MIN_OBS) & recent.notna().all() & (sd > 0)
        cols = [c for c in excess.columns if bool(ok[c])]
        if len(cols) < MIN_EVENTS:
            return {}

        arr = recent[cols].to_numpy()
        sd_arr = sd[cols].to_numpy()
        n_rows = arr.shape[0]
        pos = np.argmax(np.abs(arr), axis=0)
        idx = np.arange(len(cols))
        jump = arr[pos, idx]
        nxt = np.where(pos + 1 < n_rows, arr[np.minimum(pos + 1, n_rows - 1), idx], 0.0)
        event = np.abs(jump) >= JUMP_SIGMA * sd_arr
        signal = pd.Series(jump + nxt, index=cols)[event]

        n = len(signal)
        if n < MIN_EVENTS:
            return {}
        k = max(int(n * TAIL_FRAC), MIN_PER_SIDE)
        ranked = signal.sort_index().sort_values(ascending=False, kind="mergesort")
        longs = list(ranked.index[:k])
        shorts = list(ranked.index[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = SIDE_WEIGHT / k
        for t in shorts:
            out[str(t)] = -SIDE_WEIGHT / k
        return out
