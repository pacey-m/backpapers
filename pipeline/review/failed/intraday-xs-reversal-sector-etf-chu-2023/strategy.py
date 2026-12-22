"""Cross-sectional reversal of first-half-hour returns in sector ETFs.

Paper: Chu, X. and Song, S. (2023), "Cross-sectional reversal of intraday
returns and investor heterogeneity in an emerging market", Borsa Istanbul
Review. doi:10.1016/j.bir.2023.01.002

Rules (meta.json "rules"):
1. Use 30-minute bars. Each trading day, at the 10:00 ET decision, compute each
   ETF's return from the 09:30 open to the 10:00 close of the first bar (the
   first half-hour return).
2. Rank the ETFs that have data on that day by this return. Go long the 3
   lowest and short the 3 highest, each with weight 1/6 (gross exposure 1,
   net 0). Orders fill one minute after the decision.
3. At the 'close-1' decision, set all weights to zero to go flat. Positions are
   held only intraday.
4. No trade is made on days with fewer than 8 ETFs with valid first-bar returns.

Implementation notes
* XLC is dropped from the universe, as the extraction notes allow. It has no
  intraday prices before mid-2018, and intraday strategies get no late start,
  so including it fails data_coverage. meta.json "instruments" must list the
  same 10 ETFs (XLB XLE XLF XLI XLK XLP XLU XLV XLY XLRE). XLRE has prices
  from 2015-10 and stays in.
* The 8-ETF minimum of rule 4 still applies to the 10 remaining ETFs. An ETF
  with a missing or NaN first bar is invalid for that day.
* Decision times are "10:00" and "close-1". "close-1" also works on early-close
  days. With 30-minute bars, the bar ending at 10:00 is complete at the 10:00
  decision. Its open is the 09:30 open and its close is the 10:00 close.
* The first bar of the day is the first row whose date is the decision date. If
  there is no bar for today yet, nothing is traded.
* An ETF is valid when its first-bar open and close are finite and the open is
  positive. With at least 8 valid ETFs, the portfolio is always 3 long and
  3 short at 1/6 each.
* Ties in the ranking are broken by ticker name, so the result is
  deterministic.
* At "close-1" the strategy returns {} only if it holds something. Otherwise it
  returns None (no trade). On days with fewer than 8 valid ETFs, the 10:00
  decision returns None, because positions are already flat from the previous
  close-1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
WEIGHT = 1.0 / 6.0
MIN_VALID = 8


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV",
                "XLY", "XLRE"]
    rebalance = "I"
    decision_times = ["10:00", "close-1"]
    bar = "30Min"
    fields = ["open", "close"]
    lookback = 4

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        if t is None:
            return None

        # Rule 3: go flat at close-1 (any decision other than 10:00).
        if not (t.hour == 10 and t.minute == 0):
            return {} if len(ctx.holdings) > 0 else None

        # Rule 1: first half-hour return from today's first 30-minute bar.
        today = t.normalize()
        is_today = prices.index.normalize() == today
        if not is_today.any():
            return None
        first = prices.loc[is_today].iloc[0]

        rets: list[tuple[float, str]] = []
        for tk in self.universe:
            if ("open", tk) not in first.index or ("close", tk) not in first.index:
                continue
            o = float(first[("open", tk)])
            c = float(first[("close", tk)])
            if math.isfinite(o) and math.isfinite(c) and o > 0.0:
                r = c / o - 1.0
                if math.isfinite(r):
                    rets.append((r, tk))

        # Rule 4: need at least 8 valid ETFs.
        if len(rets) < MIN_VALID:
            return None

        # Rule 2: long the 3 lowest, short the 3 highest.
        rets.sort()
        out: dict[str, float] = {}
        for _, tk in rets[:N_SIDE]:
            out[tk] = WEIGHT
        for _, tk in rets[-N_SIDE:]:
            out[tk] = -WEIGHT
        return out
