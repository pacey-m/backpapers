"""Local threshold rebalancing signal in Canada and Australia (equity-minus-bond timing).

Paper: Ratnaike, Y. (2026), "Do Local Rebalancing Signals Predict Equity Returns?
Evidence from Canada and Australia", SSRN Working Paper. doi:10.2139/ssrn.7771500

Rules (meta.json "rules"):
1. Each country (Canada: equity XIU.TO, bonds XBB.TO; Australia: equity STW.AX,
   bonds IAF.AX) is handled separately with the same rules and gets half of the
   capital.
2. Threshold signal per country: compute daily returns of the equity ETF and the
   bond ETF from adjusted closes. Simulate a hypothetical 60/40 portfolio starting
   from 60% equity / 40% bonds on the first date in the available price window
   where both ETFs have prices. Each day, update the drifted equity weight:
   w_new = w*(1+r_eq) / (w*(1+r_eq) + (1-w)*(1+r_bond)).
3. After computing the drifted weight for a day, if |w - 0.60| > 0.05 the
   hypothetical portfolio is rebalanced: record that day's deviation d = w - 0.60
   first, then reset w to 0.60 for the following day. On days without a reset,
   d = w - 0.60 as well.
4. Signal on the decision date t: s = clip(d_t / 0.05, -1, +1). Positive s means
   equities have outperformed and rebalancers must sell equities and buy bonds;
   negative s means the opposite.
5. Position per country on each daily decision: equity ETF weight = -0.5 * s,
   bond ETF weight = +0.5 * s. Gross exposure per country is at most 1, so total
   gross is at most 2.
6. Recompute and rebalance every session (rebalance D). Any capital not used by
   the spreads stays in cash, which earns nothing.

Implementation notes
* Closes are forward-filled before computing returns, so a local holiday (a
  missing close on the NYSE calendar) gives a zero return that day.
* The simulation restarts at 60/40 on the first row of the price window where
  both ETFs of a country have prices (the window is ``lookback`` = 700 sessions),
  and runs independently per country. The start date itself has d = 0.
* d_t is the deviation on the decision date after that day's drift and before
  any reset.
* If a country has fewer than 20 valid sessions in the window, or a return is
  not finite, its weights are 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COUNTRIES = [("XIU.TO", "XBB.TO"), ("STW.AX", "IAF.AX")]
TARGET = 0.60
BAND = 0.05
CAPITAL = 0.5
MIN_SESSIONS = 20


def _deviation(eq: pd.Series, bd: pd.Series) -> float | None:
    """Deviation d_t of the simulated 60/40 equity weight on the last row."""
    both = eq.notna() & bd.notna()
    if not both.any():
        return None
    start = int(np.argmax(both.to_numpy()))
    e = eq.iloc[start:].to_numpy(dtype=float)
    b = bd.iloc[start:].to_numpy(dtype=float)
    if len(e) < MIN_SESSIONS:
        return None
    w = TARGET
    d = 0.0
    for i in range(1, len(e)):
        if e[i - 1] <= 0.0 or b[i - 1] <= 0.0:
            return None
        gross_eq = w * (e[i] / e[i - 1])
        gross_bd = (1.0 - w) * (b[i] / b[i - 1])
        total = gross_eq + gross_bd
        if not math.isfinite(total) or total <= 0.0:
            return None
        w = gross_eq / total
        d = w - TARGET
        if abs(d) > BAND:
            w = TARGET
    return d if math.isfinite(d) else None


class Strategy(BaseStrategy):
    universe = ["XIU.TO", "XBB.TO", "STW.AX", "IAF.AX"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices.ffill()
        out: dict[str, float] = {}
        for eq_t, bd_t in COUNTRIES:
            d = _deviation(filled[eq_t], filled[bd_t])
            if d is None:
                out[eq_t] = 0.0
                out[bd_t] = 0.0
                continue
            s = min(max(d / BAND, -1.0), 1.0)
            out[eq_t] = float(-CAPITAL * s)
            out[bd_t] = float(CAPITAL * s)
        return out
