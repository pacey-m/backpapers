"""Portfolio insurance with a 2x leveraged S&P 500 ETF (CPPI).

Paper: George, J. and Trainor, W. J. (2023), "Portfolio insurance using
leveraged ETFs", Financial Services Review 26, 387-403.
doi:10.61190/fsr.v26i4.3373

Rules (meta.json "rules"):
1. Traded instruments: SSO as the risky asset and SHV as the safe asset. SPY is
   a signal only and always has weight 0. The strategy is evaluated at every
   daily close, and any orders are filled at the next session's close.
2. Annual reset: at the close of the last session of each calendar year, restart
   the CPPI. Set the portfolio value VP to 1 and the floor F to 0.90 (90% of the
   year-end value) for the whole following year. Target 25% SSO and 75% SHV, and
   store that day's SPY close as the reference price. Counting the reset as a
   rebalance for the reference price is our choice.
3. Within the year, VP is the value of a model CPPI portfolio without costs. Its
   SSO and SHV holdings start from the weights of the latest reset or rebalance
   and drift with each fund's adjusted daily closes. The floor F stays fixed
   until the next annual reset.
4. Rebalance trigger: at each close, compare SPY with the reference price. A
   rebalance happens when the absolute change, SPY / reference - 1, is 2.5% or
   more.
5. On a rebalance, set the SSO weight to
   min(max(min(2.5 * (VP - F), VP), 0) / VP, 0.5), using that close's VP, and put
   the rest (1 minus the SSO weight) in SHV. Then set the reference price to that
   SPY close. The SSO weight is 0 only if VP is at or below the floor, which we
   expect rarely or never (our expectation). Effective equity exposure otherwise
   varies between 0% and 100% and is about 50% at each reset.
6. On all other days, make no change and let the positions drift. If nothing is
   held yet (the first decision), buy the model portfolio's current weights (our
   choice).

Implementation notes
* The model portfolio is rebuilt on every call from prices alone: it starts at
  the last session of the previous calendar year and is stepped forward one
  session at a time (drift first, then the trigger check).
* The reset day is the last session of December (ctx.is_month_end in month 12).
  On that day the reset takes priority over any trigger.
* lookback = 270 sessions always reaches back to the previous year's last
  session (a year has at most 253 sessions).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RISKY = "SSO"
SAFE = "SHV"
SIGNAL = "SPY"
START_VALUE = 1.0
FLOOR = 0.90
MULTIPLIER = 2.5
MAX_RISKY = 0.5
START_RISKY = 0.25
TRIGGER = 0.025


def target(risky_weight: float) -> dict[str, float]:
    return {RISKY: risky_weight, SAFE: 1.0 - risky_weight, SIGNAL: 0.0}


class Strategy(BaseStrategy):
    universe = ["SSO", "SHV", "SPY"]
    rebalance = "D"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.is_month_end and ctx.date.month == 12:
            return target(START_RISKY)

        # Row of the previous year's last session: the latest annual reset.
        start = int((prices.index.year < ctx.date.year).sum()) - 1
        if start < 0:
            return None

        risky_px = prices[RISKY].to_numpy()
        safe_px = prices[SAFE].to_numpy()
        signal_px = prices[SIGNAL].to_numpy()

        risky = START_RISKY * START_VALUE
        safe = START_VALUE - risky
        reference = signal_px[start]
        rebalanced_today = False
        for i in range(start + 1, len(prices)):
            risky *= risky_px[i] / risky_px[i - 1]
            safe *= safe_px[i] / safe_px[i - 1]
            rebalanced_today = bool(abs(signal_px[i] / reference - 1.0) >= TRIGGER)
            if rebalanced_today:
                value = risky + safe
                exposure = max(min(MULTIPLIER * (value - FLOOR), value), 0.0)
                weight = min(exposure / value, MAX_RISKY)
                risky = weight * value
                safe = value - risky
                reference = signal_px[i]

        if rebalanced_today or not ctx.holdings:
            return target(float(risky / (risky + safe)))
        return None
