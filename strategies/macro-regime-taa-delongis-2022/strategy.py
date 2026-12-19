"""Macro regime tactical asset allocation (price-proxy version).

Paper: de Longis, A. and Ellis, D. (2022), "Tactical Asset Allocation, Risk
Premia, and the Business Cycle: A Macro Regime Approach", The Journal of
Portfolio Management. doi:10.3905/jpm.2022.1.456

Rules (meta.json "rules"):
1. At each month-end, compute the growth proxy G: the 3-month (63 sessions) log
   change of the ratio (mean price of XLI, XLY, XLB) / (mean price of XLP, XLU,
   XLV). G is up if the change is > 0, otherwise down.
2. Compute the risk-appetite proxy R: the 3-month (63 sessions) log change of
   the ratio HYG / IEF. R is up if the change is > 0, otherwise down.
3. Regime mapping: G up and R up = expansion; G down and R up = recovery;
   G up and R down = slowdown; G down and R down = contraction.
4. Expansion weights: SPY 0.4, EFA 0.2, HYG 0.2, DBC 0.2.
5. Recovery weights: SPY 0.4, EEM 0.2, HYG 0.2, LQD 0.2.
6. Slowdown weights: IEF 0.3, TLT 0.2, GLD 0.2, SPY 0.3.
7. Contraction weights: TLT 0.4, IEF 0.3, GLD 0.2, remaining 0.1 in cash
   (no interest).
8. All weights are long-only and the signal ETFs not listed in a regime get
   weight 0. Trade at the next session's close after the month-end decision.
   Expected to be fully invested except for the 10% cash in contraction.

Implementation notes
* The 63-session log change compares the decision date's close (last row) with
  the close 63 sessions earlier (row -64), so 64 rows are needed; lookback = 80.
* "Mean price" is the simple average of the three adjusted closes, as in the
  extraction notes.
* A NaN or zero in a ratio (should not happen with the engine's data) counts as
  a change that is not > 0, i.e. "down", the simplest reading of rule 1/2.
* Execution at the next session's close is the engine's EXEC_LAG. The forced
  first decision (not a month-end) uses the same calculation on its close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 63
CYCLICAL = ["XLI", "XLY", "XLB"]
DEFENSIVE = ["XLP", "XLU", "XLV"]

REGIME_WEIGHTS: dict[str, dict[str, float]] = {
    "expansion": {"SPY": 0.4, "EFA": 0.2, "HYG": 0.2, "DBC": 0.2},
    "recovery": {"SPY": 0.4, "EEM": 0.2, "HYG": 0.2, "LQD": 0.2},
    "slowdown": {"IEF": 0.3, "TLT": 0.2, "GLD": 0.2, "SPY": 0.3},
    "contraction": {"TLT": 0.4, "IEF": 0.3, "GLD": 0.2},
}


def _log_change_up(series: pd.Series) -> bool:
    """True if ln(series[t] / series[t-63]) > 0; False otherwise (incl. NaN)."""
    now = float(series.iloc[-1])
    then = float(series.iloc[-1 - WINDOW])
    if not (math.isfinite(now) and math.isfinite(then)) or now <= 0.0 or then <= 0.0:
        return False
    return math.log(now / then) > 0.0


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EFA", "EEM", "HYG", "LQD", "IEF", "TLT", "GLD", "DBC",
        "XLI", "XLY", "XLB", "XLP", "XLU", "XLV",
    ]
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        growth_ratio = prices[CYCLICAL].mean(axis=1) / prices[DEFENSIVE].mean(axis=1)
        risk_ratio = prices["HYG"] / prices["IEF"]
        g_up = _log_change_up(growth_ratio)
        r_up = _log_change_up(risk_ratio)

        if g_up and r_up:
            regime = "expansion"
        elif r_up:
            regime = "recovery"
        elif g_up:
            regime = "slowdown"
        else:
            regime = "contraction"

        target = REGIME_WEIGHTS[regime]
        return {t: float(target.get(t, 0.0)) for t in self.universe}
