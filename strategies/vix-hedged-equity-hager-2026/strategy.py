"""S&P 500 hedged against VIX changes (unspanned equity premium).

Paper: Hager, D. and Jehli, M. (2026), "The Equity Premium across VIX States",
SSRN working paper 7787599. doi:10.2139/ssrn.7787599

Rules (meta.json "rules"):
1. At each month-end, compute monthly returns of SPY and VIXY from month-end
   closes for the last 36 months.
2. Estimate beta by OLS of SPY monthly return on VIXY monthly return (with
   intercept) over those 36 months. Beta is normally negative.
3. Target weights: SPY = +1.0. VIXY = -beta (long VIXY when beta is negative),
   floored at 0 and capped at 0.5.
4. The rest of the capital is held in cash earning nothing. Gross exposure is
   therefore at most 1.5.
5. Hold the weights until the next month-end.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest "month-end" row. (The engine's forced
  initial decision is not a month-end; there the latest close stands in for it.)
  If the window starts mid-month, that month's last close in the window is still
  its true month-end close, so it is a valid starting point.
* Data limit: warm-up data starts 2015-01-02, which caps lookback at 754
  sessions (about 35.9 months). 36 monthly returns need 37 month-end closes,
  about 757 sessions, so the window holds 36 returns only in some months and 35
  in the others. The beta therefore uses the last 36 monthly returns when the
  window holds them, and the 35 it holds otherwise. Treating 35 as enough is
  forced by the engine's window, not by the rules; with a strict 36-return
  minimum the hedge would almost never be set.
* OLS slope with intercept = cov(SPY, VIXY) / var(VIXY) over those returns.
* If fewer than 35 monthly returns are available, hold SPY only. If the
  regression is degenerate (zero or non-finite variance or beta), VIXY = 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 36
MIN_MONTHS = 35  # most the 754-session window always holds (see notes)
SPY_WEIGHT = 1.0
VIXY_CAP = 0.5


class Strategy(BaseStrategy):
    universe = ["SPY", "VIXY"]
    rebalance = "M"
    lookback = 754

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        rets = month_end.pct_change().dropna().iloc[-MONTHS:]
        if len(rets) < MIN_MONTHS:
            return {"SPY": SPY_WEIGHT, "VIXY": 0.0}

        x = rets["VIXY"]
        y = rets["SPY"]
        var_x = float(((x - x.mean()) ** 2).sum())
        cov_xy = float(((x - x.mean()) * (y - y.mean())).sum())
        if not math.isfinite(var_x) or var_x <= 0.0 or not math.isfinite(cov_xy):
            return {"SPY": SPY_WEIGHT, "VIXY": 0.0}

        beta = cov_xy / var_x
        if not math.isfinite(beta):
            return {"SPY": SPY_WEIGHT, "VIXY": 0.0}
        vixy = min(max(-beta, 0.0), VIXY_CAP)
        return {"SPY": SPY_WEIGHT, "VIXY": float(vixy)}
