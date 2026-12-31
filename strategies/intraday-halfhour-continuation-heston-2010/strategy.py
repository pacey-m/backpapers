"""Intraday half-hour reversal across sector and industry ETFs.

Paper: Heston, S. L., Korajczyk, R. A. and Sadka, R. (2010), "Intraday Patterns
in the Cross-section of Stock Returns", The Journal of Finance.
doi:10.1111/j.1540-6261.2010.01573.x (arXiv:1005.3535)

Rules (meta.json "rules"):
1. Universe: 30 US sector and industry ETFs (our choice, replacing the paper's
   NYSE common stocks): XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE, XBI,
   XHB, XME, XOP, XRT, KBE, KRE, KIE, IBB, SMH, IYT, ITB, ITA, IGV, IHI, IHF,
   OIH, GDX, XPH, IYZ.
2. Split each regular session into half-hour intervals from 09:30 to 16:00
   Eastern (13 on a full day). Each interval's return is the last price in the
   interval divided by the price at its start, minus 1. The first interval
   starts at the 09:30 open, so no overnight return is ever included.
3. Before each holding interval, compute for each ETF the simple average of its
   returns over the 12 most recently completed half-hour intervals (lags 1 to
   12), running back into the previous session where needed. The 13th lag, which
   on full days is the same time of day one session earlier, is not used.
4. Rank the ETFs on this average. Buy the lowest decile (the 3 lowest of 30)
   and short the highest decile (the 3 highest), equal-weighted: +1/3 of NAV in
   each long and -1/3 in each short, so 100% long and 100% short. All other ETFs
   have zero weight.
5. Hold the portfolio for one half-hour interval only, then re-rank and replace
   it with the new one.
6. Timing: at 10:00, 10:30 and so on every half-hour up to 15:30, set the
   portfolio for the interval just starting (orders fill one minute later). At
   close-1, set all weights to zero so nothing is held overnight. At the close,
   rank on the last 12 intervals of the day and set the portfolio for the next
   session's first interval, filled at the next open (our choice of execution).

Implementation notes
* 30-minute bars. A session's first bar returns close / open - 1; later bars
  return close / previous close - 1 within the same session.
* The average uses the available returns among the last 12 intervals. An ETF
  with fewer than 10 of them is excluded (our choice).
* The decile size is max(1, round(0.1 * eligible ETFs)), which is 3 for 30, and
  each position is 1 / decile size. Ties are broken by ticker name.
* All weights are zero if fewer than 12 intervals exist or fewer than 20 ETFs
  are eligible.
* The close-1 decision is the only one at minute 59 (15:59, or 12:59 on an
  early close). Clock times after an early close are skipped by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LAGS = 12
MIN_RETURNS = 10
MIN_ELIGIBLE = 20
DECILE = 0.1
FLATTEN_MINUTE = 59


class Strategy(BaseStrategy):
    universe = [
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE",
        "XBI", "XHB", "XME", "XOP", "XRT", "KBE", "KRE", "KIE", "IBB", "SMH",
        "IYT", "ITB", "ITA", "IGV", "IHI", "IHF", "OIH", "GDX", "XPH", "IYZ",
    ]
    rebalance = "I"
    decision_times = [
        "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
        "13:30", "14:00", "14:30", "15:00", "15:30", "close-1", "close",
    ]
    bar = "30Min"
    fields = ["open", "close"]
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if not ctx.is_close and ctx.time.minute == FLATTEN_MINUTE:
            return flat

        close = prices["close"]
        if len(close) < N_LAGS:
            return flat

        # Price at the start of each interval: the open for a session's first
        # bar (no overnight return), otherwise the previous bar's close.
        first_bar = ~close.index.normalize().duplicated()
        start = close.shift(1)
        start.loc[first_bar] = prices["open"].loc[first_bar]

        recent = (close / start - 1.0).iloc[-N_LAGS:]
        average = recent.mean()
        available = recent.count()
        eligible = [t for t in self.universe if available[t] >= MIN_RETURNS]
        if len(eligible) < MIN_ELIGIBLE:
            return flat

        ranked = sorted(eligible, key=lambda t: (float(average[t]), t))
        size = max(1, round(DECILE * len(ranked)))
        target = dict(flat)
        for ticker in ranked[:size]:
            target[ticker] = 1.0 / size
        for ticker in ranked[-size:]:
            target[ticker] = -1.0 / size
        return target
