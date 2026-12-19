"""Market-implied macro dashboard: equity vs Treasury tilt.

Paper: Clewell, D., Faulkner-MacDonagh, C., Giroux, D., Page, S. and
Shriver, C. (2017), "Macroeconomic Dashboards for Tactical Asset Allocation",
The Journal of Portfolio Management 44(2), 50-63. doi:10.3905/jpm.2018.44.2.050

Rules (meta.json "rules"):
1. At each month-end, compute five indicators, each from the 63-session (about
   3-month) return of a price ratio, using adjusted closes.
2. Credit: HYG/IEF ratio. Cyclicals: XLY/XLP ratio. Inflation expectations:
   TIP/IEF ratio. Metals vs gold: DBB/GLD ratio. Dollar: UUP, with the sign
   inverted so a falling dollar is risk-on.
3. Each indicator votes +1 if its 63-session change is above 0 and -1
   otherwise. The score is the average of the five votes, between -1 and +1.
4. Target weights: SPY = 0.5 * score, IEF = -0.5 * score, so gross exposure is
   at most 1. The rest is cash, which earns nothing.
5. A score of 0 means no position. Trades execute at the next session's close.
6. The strategy is long SPY and short IEF when the score is positive and short
   SPY and long IEF when it is negative. It is expected to be near flat in
   mixed regimes.

Implementation notes
* The decision date's close (the month-end close; on the engine's forced first
  decision, the latest close) is the last row of ``prices``. The 63-session
  change is ratio[t] / ratio[t - 63 sessions] - 1, so 64 rows are needed.
* Dollar vote: +1 when UUP's 63-session change is below 0, -1 otherwise (the
  inverted-sign reading of rule 2 applied to rule 3's "above 0" test).
* If any indicator lacks history (too few rows, NaN or non-positive prices),
  the decision is skipped (return None, keep positions).
* HYG, XLY, XLP, TIP, DBB, GLD and UUP are signal-only and always get weight 0.
* With five votes the score can never be exactly 0; rule 5 is still coded.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 63
SCALE = 0.5
RATIOS = [("HYG", "IEF"), ("XLY", "XLP"), ("TIP", "IEF"), ("DBB", "GLD")]
DOLLAR = "UUP"


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "HYG", "XLY", "XLP", "TIP", "DBB", "GLD", "UUP"]
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        now = prices.iloc[-1]
        then = prices.iloc[-(WINDOW + 1)]

        def change(num: str, den: str | None = None) -> float:
            values = [float(now[num]), float(then[num])]
            if den is not None:
                values += [float(now[den]), float(then[den])]
            if any(not math.isfinite(v) or v <= 0.0 for v in values):
                return math.nan
            if den is None:
                return values[0] / values[1] - 1.0
            return (values[0] / values[2]) / (values[1] / values[3]) - 1.0

        changes = [change(a, b) for a, b in RATIOS]
        dollar = change(DOLLAR)
        if any(math.isnan(c) for c in changes) or math.isnan(dollar):
            return None

        votes = [1.0 if c > 0.0 else -1.0 for c in changes]
        votes.append(1.0 if dollar < 0.0 else -1.0)
        score = sum(votes) / len(votes)

        out = {t: 0.0 for t in self.universe}
        if score != 0.0:
            out["SPY"] = float(SCALE * score)
            out["IEF"] = float(-SCALE * score)
        return out
