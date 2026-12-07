"""12-month own-trend switch between US equities and T-bills (SPY / SHY).

Paper: Lee, S. (2026), "Momentum as a Market Regularity: Historical Evidence,
Distinct Signals, and Portfolio Value", SSRN Working Paper 7707479.
doi:10.2139/ssrn.7707479

Rules (meta.json "rules"):
1. Decisions are made on the last session of each month, using adjusted closing
   prices.
2. Signal: compute SPY's trailing 12-month total return as its close on the
   current month-end divided by its close on the month-end 12 months earlier,
   minus 1. Compute SHY's trailing 12-month return the same way.
3. If SPY's 12-month return is greater than SHY's 12-month return (positive
   excess return over the T-bill proxy), set the weights to 100% SPY and 0% SHY.
4. Otherwise, set the weights to 0% SPY and 100% SHY.
5. The portfolio is always fully invested in exactly one of the two ETFs. There
   is no leverage and no shorting.
6. Trades occur only when the signal flips. Holding the same position at the
   next month-end needs no trade.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest row, so it is the "current month-end
  close". The engine's forced first decision is not a month-end; there the
  latest close stands in for it, compared with the month-end close 12 months
  before.
* lookback = 300 sessions (about 14 months) always holds at least 13 month-ends.
  With fewer than 13, or a NaN / non-positive price, the strategy holds 100% SHY.
* Ties (equal 12-month returns) are risk-off (SHY).
* Rule 6: if the portfolio already holds only the target ETF, return None (no
  trade); otherwise return the full switch.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RISKY = "SPY"
SAFE = "SHY"
MONTHS = 12


def _trailing_return(month_end: pd.Series) -> float:
    if len(month_end) < MONTHS + 1:
        return math.nan
    now = float(month_end.iloc[-1])
    then = float(month_end.iloc[-(MONTHS + 1)])
    if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
        return math.nan
    return now / then - 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "SHY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        r_risky = _trailing_return(month_end[RISKY])
        r_safe = _trailing_return(month_end[SAFE])

        risk_on = math.isfinite(r_risky) and math.isfinite(r_safe) and r_risky > r_safe
        target, other = (RISKY, SAFE) if risk_on else (SAFE, RISKY)

        held_target = ctx.holdings.get(target, 0.0) > 0.0
        held_other = ctx.holdings.get(other, 0.0) != 0.0
        if held_target and not held_other:
            return None
        return {target: 1.0, other: 0.0}
