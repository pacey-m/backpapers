"""Multi-asset trend following with risk parity weights (incl. global REITs).

Paper: Moss, A., Clare, A., Thomas, S. and Seaton, J. (2015), "Trend Following
and Momentum Strategies for Global REITs", Journal of Real Estate Portfolio
Management 21(1), 21-31. doi:10.1080/10835547.2015.12089969

Rules (meta.json "rules"):
1. The portfolio has four asset-class sleeves: developed equities (URTH), global
   government bonds (40% IEF and 60% BWX, our choice of proxy), commodities (DJP)
   and global REITs (REET). BIL stands for US Treasury bills.
2. Signals are computed at the last session of each month from month-end adjusted
   closes. The bond sleeve is one series whose monthly return is 0.4 times IEF's
   return plus 0.6 times BWX's return (our choice), compounded into a price level.
3. For each sleeve, measure volatility as the sample standard deviation of its
   last 12 monthly returns (one year of monthly data; the estimator is our
   choice).
4. Set each sleeve's risk parity weight proportional to the inverse of its
   volatility, normalised so the four weights sum to 100%. The volatility is that
   of the asset itself, before any trend filter (our choice). Recompute every
   month-end.
5. For each sleeve, compute the 10-month simple moving average of month-end
   levels, using the current month-end and the nine before it (our choice of
   window construction).
6. If the sleeve's month-end level is above its 10-month average, hold the sleeve
   at its risk parity weight; the bond sleeve's weight is split 40% to IEF and 60%
   to BWX. Otherwise (at or below the average) that weight goes to BIL instead,
   and it is not shared among the other sleeves.
7. No short positions and no leverage: target weights, including BIL, are
   non-negative and sum to 100%. They are held until the next month-end.

Implementation notes
* Month-end closes are the last close of each calendar month in the window, up to
  and including the decision date. (The engine's one forced initial decision is
  not a month-end; there the latest close stands in for the current month-end.)
* The bond series is built from the IEF and BWX month-end returns over the whole
  window, starting at a level of 1, and is used for both volatility and trend.
* 12 monthly returns need 13 month-end closes. With fewer, or if a volatility is
  not a positive number, the portfolio is held entirely in BIL.
* BIL is not used in any volatility or trend calculation.
* lookback = 300 sessions (about 14 months) always contains at least 13 months.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_MONTHS = 12
SMA_MONTHS = 10
BOND_MIX = {"IEF": 0.4, "BWX": 0.6}
BOND = "BOND"
CASH = "BIL"


class Strategy(BaseStrategy):
    universe = ["URTH", "IEF", "BWX", "DJP", "REET", "BIL"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        assets = ["URTH", "IEF", "BWX", "DJP", "REET"]
        month_end = prices[assets].groupby(prices.index.to_period("M")).last().dropna()
        if len(month_end) < VOL_MONTHS + 1:
            return {CASH: 1.0}

        bond_return = sum(
            share * month_end[ticker].pct_change() for ticker, share in BOND_MIX.items()
        )
        levels = pd.DataFrame(
            {
                "URTH": month_end["URTH"],
                BOND: (1.0 + bond_return.fillna(0.0)).cumprod(),
                "DJP": month_end["DJP"],
                "REET": month_end["REET"],
            }
        )

        vol = levels.pct_change().iloc[-VOL_MONTHS:].std(ddof=1)
        if not bool((np.isfinite(vol) & (vol > 0.0)).all()):
            return {CASH: 1.0}
        inverse = 1.0 / vol
        risk_parity = inverse / inverse.sum()

        sma = levels.iloc[-SMA_MONTHS:].mean()
        in_trend = levels.iloc[-1] > sma

        target = {ticker: 0.0 for ticker in self.universe}
        for sleeve in levels.columns:
            weight = float(risk_parity[sleeve])
            if not in_trend[sleeve]:
                target[CASH] += weight
            elif sleeve == BOND:
                for ticker, share in BOND_MIX.items():
                    target[ticker] = share * weight
            else:
                target[sleeve] = weight
        return target
