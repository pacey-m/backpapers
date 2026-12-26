"""Annual tactical stock-bond allocation from rates, term spread and dividend yield.

Paper: An, B.-J. (2016), "Three Essays on Asset Pricing", doctoral dissertation,
Columbia Academic Commons. doi:10.7916/d8c82nv1 (second essay, tactical asset
allocation).

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. The target is set from data as of
   the last session of the most recent December (the current session if it is the
   last session of December) and stays unchanged until the next December.
2. All signals use closes on or before that December decision date, with missing
   yield values forward-filled. Short rate r = ^IRX close / 100.
3. Two-year yield proxy: y2 = r + (1.75 / 4.75) * (y5 - r), where
   y5 = ^FVX close / 100. Term spread s = ^TNX close / 100 - y2.
4. Dividend yield d = (SPY_t / SPY_{t-252}) / (GSPC_t / GSPC_{t-252}) - 1 + 0.0009,
   using SPY adjusted closes and ^GSPC closes over the past 252 sessions; floor d
   at 0.
5. Forecast monthly excess stock return:
   ms = -0.0028 + 0.0055*r + 0.0108*s + 0.2235*d.
6. Forecast monthly excess bond return: mb = -0.0020 + 0.0340*r + 0.2653*s.
7. Convert to annual expected simple excess returns: es = 12*ms + 0.1455^2/2 and
   eb = 12*mb + 0.0683^2/2.
8. With stock volatility 0.1455, bond volatility 0.0683, correlation 0.10 and risk
   aversion 7.9, let V = 0.1455^2 + 0.0683^2 - 2*0.10*0.1455*0.0683. The stock
   weight is w = (es - eb + 7.9*(0.0683^2 - 0.10*0.1455*0.0683)) / (7.9*V).
9. Clip w to the range [-0.5, 1.5]. Hold w in SPY and 1 - w in IEF, so the
   portfolio is always fully invested with no cash position. Signal-only tickers
   have weight 0.
10. The portfolio is an allocation that is always invested. With recent low
    dividend yields, the stock weight is expected to be well below that of a
    conventional 60/40 mix most of the time.

Implementation notes
* The December decision row is the current row only when the current date is the
  last session of December. Otherwise it is the last December row of the previous
  year. This also covers the engine's forced initial decision in late December
  2017, which is not a month-end and so uses the December 2016 target.
* The 252-session lag is taken by row position relative to the decision row.
* Signal series are forward-filled. If there is not enough history or an input is
  still missing, the positions are left unchanged.
* Rule 10 describes the expected outcome and adds no trading condition.
* lookback = 520 sessions covers a decision row up to about a year back plus the
  252 sessions before it.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

YIELD_LAG = 252
FEE = 0.0009
TWO_YEAR_FRACTION = 1.75 / 4.75

STOCK_CONST, STOCK_R, STOCK_S, STOCK_D = -0.0028, 0.0055, 0.0108, 0.2235
BOND_CONST, BOND_R, BOND_S = -0.0020, 0.0340, 0.2653

STOCK_VOL = 0.1455
BOND_VOL = 0.0683
CORRELATION = 0.10
RISK_AVERSION = 7.9

MIN_WEIGHT = -0.5
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "^GSPC", "^IRX", "^TNX", "^FVX"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        data = prices.ffill()

        if ctx.date.month == 12 and ctx.is_month_end:
            row = len(data) - 1
        else:
            in_last_december = (data.index.year == ctx.date.year - 1) & (data.index.month == 12)
            rows = np.flatnonzero(in_last_december)
            if len(rows) == 0:
                return None
            row = int(rows[-1])
        if row < YIELD_LAG:
            return None

        now = data.iloc[row]
        then = data.iloc[row - YIELD_LAG]

        r = float(now["^IRX"]) / 100.0
        y5 = float(now["^FVX"]) / 100.0
        y10 = float(now["^TNX"]) / 100.0
        y2 = r + TWO_YEAR_FRACTION * (y5 - r)
        s = y10 - y2

        total_return = float(now["SPY"]) / float(then["SPY"])
        price_return = float(now["^GSPC"]) / float(then["^GSPC"])
        d = total_return / price_return - 1.0 + FEE

        if not (math.isfinite(r) and math.isfinite(s) and math.isfinite(d)):
            return None
        d = max(d, 0.0)

        ms = STOCK_CONST + STOCK_R * r + STOCK_S * s + STOCK_D * d
        mb = BOND_CONST + BOND_R * r + BOND_S * s
        es = 12.0 * ms + STOCK_VOL ** 2 / 2.0
        eb = 12.0 * mb + BOND_VOL ** 2 / 2.0

        covariance = CORRELATION * STOCK_VOL * BOND_VOL
        variance = STOCK_VOL ** 2 + BOND_VOL ** 2 - 2.0 * covariance
        w = (es - eb + RISK_AVERSION * (BOND_VOL ** 2 - covariance)) / (RISK_AVERSION * variance)
        w = min(max(w, MIN_WEIGHT), MAX_WEIGHT)

        return {"SPY": float(w), "IEF": float(1.0 - w)}
