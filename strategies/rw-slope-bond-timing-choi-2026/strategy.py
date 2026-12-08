"""Random-walk yield-slope timing of Treasuries.

Paper: Choi, H. (2026), "A Tale of Two Agents: Rethinking the Benchmark for
Bond Return Predictability", SSRN Working Paper. doi:10.2139/ssrn.7682408

Rules (meta.json "rules"):
1. Rebalance at the last NYSE session of each month, using closes on that date.
2. Read yields in percent from ^IRX (y_s), ^FVX (y5) and ^TNX (y10) and convert
   them to decimals by dividing by 100. If any yield is missing on the date, use
   its most recent available value.
3. Carry = y10 - y_s.
4. Roll-down = D * (y10 - y5) / 5, with D = 7.5 (approximate duration of IEF).
   The term (y10 - y5) / 5 is the curve slope per year of maturity between the
   5- and 10-year points.
5. Expected annual excess return of IEF: E = carry + roll-down.
6. Variance forecast: V = variance of IEF's last 63 daily simple returns,
   multiplied by 252.
7. Target weight: w = E / (5 * V), with risk aversion gamma = 5.
8. Clip w to the interval [-1, 2] (Campbell-Thompson style portfolio constraint).
9. Hold w of NAV in IEF and leave the remainder (1 - w, possibly negative when
   levered) in uninvested cash, which earns nothing.
10. The signal-only tickers ^IRX, ^FVX and ^TNX always have weight 0.

Implementation notes
* Yields are forward-filled over the window, then the last value is used. If a
  yield has no value at all in the window, or E is not finite, IEF is held at 0.
* "Variance" is the sample variance (pandas default, ddof = 1) of the daily
  simple returns, annualised by 252.
* If fewer than 63 IEF returns are available, the available ones are used as
  long as there are at least 20; otherwise all weights are 0. If V is zero or
  NaN, IEF is held at 0.
* The engine's forced first decision (not a month-end) uses that date's closes.
* lookback = 70 sessions comfortably holds the 64 prices needed for 63 returns.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ASSET = "IEF"
SHORT, FIVE, TEN = "^IRX", "^FVX", "^TNX"
DURATION = 7.5
SLOPE_SPAN_YEARS = 5.0
VAR_WINDOW = 63
MIN_RETURNS = 20
ANNUALISE = 252.0
GAMMA = 5.0
W_MIN, W_MAX = -1.0, 2.0


class Strategy(BaseStrategy):
    universe = ["IEF", "^IRX", "^FVX", "^TNX"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}

        yields = prices[[SHORT, FIVE, TEN]].ffill().iloc[-1] / 100.0
        y_s, y5, y10 = float(yields[SHORT]), float(yields[FIVE]), float(yields[TEN])
        carry = y10 - y_s
        roll_down = DURATION * (y10 - y5) / SLOPE_SPAN_YEARS
        expected = carry + roll_down
        if not math.isfinite(expected):
            return out

        rets = prices[ASSET].pct_change().dropna().iloc[-VAR_WINDOW:]
        if len(rets) < MIN_RETURNS:
            return out
        var = float(rets.var()) * ANNUALISE
        if not math.isfinite(var) or var <= 0.0:
            return out

        w = expected / (GAMMA * var)
        out[ASSET] = float(min(max(w, W_MIN), W_MAX))
        return out
