"""Two-day moving average rule on the Russell 2000 (traded with IWM).

Paper: Hsu, P.-H. and Kuan, C.-M. (2005), "Re-Examining the Profitability of
Technical Analysis with White's Reality Check", Journal of Financial
Econometrics. Rules follow the 2004 working paper:
https://www.econ.sinica.edu.tw/~econ/pdfPaper/04-A003.pdf

Rules (meta.json "rules"):
1. Trade one instrument, IWM (Russell 2000 ETF), with the whole portfolio. The
   rule is the paper's best Russell 2000 rule by mean return: a simple 2-day
   moving average with no band.
2. On every NYSE session, decide one minute before the close ("close-1"). Take
   today's latest IWM price as today's close P(t) and the previous session's
   closing price as P(t-1). The 2-day moving average is (P(t) + P(t-1)) / 2,
   including today (our choice). The order fills at the close.
3. If P(t) is above the 2-day average (equivalently, above P(t-1)), set the
   target weight to +1.0 (long 100% of NAV) (our choice of crossover direction,
   the usual trend-following one).
4. If P(t) is below the 2-day average (below P(t-1)), set the target weight to
   -1.0 (short 100% of NAV). If P(t) equals P(t-1), make no change (our choice).
5. Apply no band, delay filter, holding period, stop or volatility scaling. The
   position stays until the next session's decision. The strategy is always
   long or short once the first signal has occurred.

Implementation notes
* 1-minute bars, so that P(t) is the price of the last minute completed by the
  decision time. P(t-1) is the last bar of the previous session in the window,
  on the same adjusted basis as P(t).
* A session has at most 389 completed bars at "close-1", so lookback = 400
  always reaches back into the previous session.
* P(t) > (P(t) + P(t-1)) / 2 is the same test as P(t) > P(t-1), which is what
  the code compares.
* The +1 or -1 target is sent every session, as rules 3 and 4 set it.
* With no previous close in the window nothing is held. With no bar yet today
  there is no P(t), so the position is left unchanged.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IWM"
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["IWM"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        is_today = close.index.normalize() == ctx.time.normalize()
        today = close[is_today]
        earlier = close[~is_today]
        if earlier.empty:
            return {}
        if today.empty:
            return None

        latest = float(today.iloc[-1])
        previous = float(earlier.iloc[-1])
        if latest > previous:
            return {TICKER: WEIGHT}
        if latest < previous:
            return {TICKER: -WEIGHT}
        return None
