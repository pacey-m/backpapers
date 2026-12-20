"""India VIX regime timing of an India equity ETF (FII flow deterrence).

Paper: Garg, R. and Kumari, A. (2026), "Impact of DIIs, Volatility, GDP growth
and Sustainability Metrics on FII Flows in India", DIAS Technology Review.
https://journalskart.com/journals/dias-technology-review/article/view/1351
(The paper is a regression; the trading rule below is the library's own
construction from its negative VIX/FII-flow finding.)

Rules (meta.json "rules"):
1. Decide at the last session of each week. Signal inputs are the India VIX
   close (^INDIAVIX) and INDA. Both series must have data on the decision date.
   Forward-fill India VIX over any missing US-session days.
2. Compute the 120-session simple moving average of India VIX, including the
   current day.
3. Compute the ratio r = VIX_today / MA120.
4. If r > 1.05 (volatility elevated), set INDA weight to -1.0 (short).
5. If r < 0.95 (volatility calm), set INDA weight to +1.0 (long).
6. If r is between 0.95 and 1.05, keep the previous INDA weight unchanged (no
   change). At the very first decision with no prior position, use +1.0 if
   r <= 1 and -1.0 otherwise.
7. ^INDIAVIX weight is always 0. No cash interest is assumed.

Implementation notes
* India VIX is forward-filled onto the US (NYSE) session rows passed in, so
  the "120 sessions" of the moving average are US sessions of forward-filled
  VIX values. Read together, rules 1's "must have data" and "forward-fill" are
  taken to mean: INDA must have a close on the decision date, and India VIX
  must have a value there after forward-filling. If either is missing, or
  fewer than 120 VIX values are available, nothing is traded (return None).
* Outside the 0.95-1.05 band the INDA weight is set to exactly +1.0 or -1.0
  at every weekly decision (rules 4-5 say "set"), so drift is reset weekly.
  Inside the band the position is kept untouched (return None), unless no
  INDA position is held yet, in which case rule 6's first-decision rule applies.
* ^INDIAVIX is signal-only and always gets weight 0.
* lookback = 150 sessions leaves room for VIX gaps around the 120-value window.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "INDA"
SIGNAL = "^INDIAVIX"
MA_WINDOW = 120
UPPER = 1.05
LOWER = 0.95
FIRST_SPLIT = 1.0


class Strategy(BaseStrategy):
    universe = ["INDA", "^INDIAVIX"]
    rebalance = "W"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        inda_today = prices[TRADED].iloc[-1]
        vix = prices[SIGNAL].ffill()
        if pd.isna(inda_today) or vix.notna().sum() < MA_WINDOW:
            return None

        window = vix.iloc[-MA_WINDOW:]
        vix_today = float(window.iloc[-1])
        if window.isna().any() or math.isnan(vix_today):
            return None
        ma = float(window.mean())
        if not (ma > 0.0) or not math.isfinite(vix_today):
            return None
        r = vix_today / ma

        if r > UPPER:
            target = -1.0
        elif r < LOWER:
            target = 1.0
        elif ctx.holdings.get(TRADED, 0.0) == 0.0:
            target = 1.0 if r <= FIRST_SPLIT else -1.0
        else:
            return None

        return {TRADED: target, SIGNAL: 0.0}
