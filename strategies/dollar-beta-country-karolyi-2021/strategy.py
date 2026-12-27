"""Dollar-factor beta sort on country equity ETFs.

Paper: Karolyi, G. A. and Wu, Y. (2021), "Is Currency Risk Priced in Global
Equity Markets?", Review of Finance. doi:10.1093/rof/rfaa026

Rules (meta.json "rules"):
1. Traded assets are the 38 country ETFs: SPY, EWC, EWJ, EWA, ENZL, EWH, EWS,
   EWU, EWG, EWQ, EWI, EWP, EWN, EWK, EWO, EWL, EWD, EDEN, EFNL, ENOR, EIRL,
   EIS, EWZ, EWW, ECH, EPU, MCHI, INDA, EWY, EWT, EIDO, EWM, THD, EPHE, EPOL,
   TUR, EZA, GREK. ACWI, FXE, FXY, FXB, FXF, FXC and FXA are signal-only and
   always have zero weight.
2. Decide on the last session of each month. From daily adjusted closes up to
   that date, take the last close of each calendar week (the current week's
   value is the decision-date close) and compute simple weekly returns. Use the
   most recent 104 weekly returns.
3. Market factor MKT: the weekly return of ACWI.
4. Dollar factor DOL: the equal-weighted average of the weekly returns of FXE,
   FXY, FXB, FXF, FXC and FXA (positive when foreign currencies rise against
   the dollar).
5. Carry factor CAR: the average weekly return of FXA and FXC minus the average
   weekly return of FXY and FXF.
6. For each country ETF with all 104 weekly returns, run an ordinary least
   squares regression over those weeks of its weekly return on a constant, MKT,
   DOL and CAR. The signal is the coefficient on DOL.
7. Rank the eligible ETFs by DOL beta and let n be the number of eligible ETFs
   divided by 3, rounded down. Buy the n highest-beta ETFs at +1/n each and
   short the n lowest-beta ETFs at -1/n each (100% long, 100% short). All other
   ETFs have zero weight.
8. If fewer than 15 country ETFs are eligible, or any factor series lacks the
   104 weekly returns, hold nothing.
9. Weights are held until the next month-end decision.

Implementation notes
* Calendar weeks run Monday to Sunday. Each week's close is the last available
  daily close in that week; 105 weekly closes give the 104 returns.
* A series has all 104 returns only if all 105 weekly closes are present.
  Nothing is forward-filled.
* Ties in beta are broken by ticker (ascending order of (beta, ticker)).
* The engine's forced initial decision is not a month-end; the same calculation
  is applied to the data up to that date.
* lookback = 560 sessions always covers at least 105 calendar weeks.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COUNTRY_ETFS = [
    "SPY", "EWC", "EWJ", "EWA", "ENZL", "EWH", "EWS", "EWU", "EWG", "EWQ",
    "EWI", "EWP", "EWN", "EWK", "EWO", "EWL", "EWD", "EDEN", "EFNL", "ENOR",
    "EIRL", "EIS", "EWZ", "EWW", "ECH", "EPU", "MCHI", "INDA", "EWY", "EWT",
    "EIDO", "EWM", "THD", "EPHE", "EPOL", "TUR", "EZA", "GREK",
]
MARKET = "ACWI"
CURRENCY_ETFS = ["FXE", "FXY", "FXB", "FXF", "FXC", "FXA"]
CARRY_LONG = ["FXA", "FXC"]
CARRY_SHORT = ["FXY", "FXF"]
FACTOR_ETFS = [MARKET] + CURRENCY_ETFS

RETURN_WEEKS = 104
MIN_ELIGIBLE = 15
BUCKETS = 3
DOL_COLUMN = 2  # regressors are [constant, MKT, DOL, CAR]


class Strategy(BaseStrategy):
    universe = COUNTRY_ETFS + FACTOR_ETFS
    rebalance = "M"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.groupby(prices.index.to_period("W-SUN")).last()
        weekly = weekly.iloc[-(RETURN_WEEKS + 1):]
        if len(weekly) < RETURN_WEEKS + 1:
            return {}

        complete = weekly.notna().all()
        if not all(bool(complete[t]) for t in FACTOR_ETFS):
            return {}
        eligible = [t for t in COUNTRY_ETFS if bool(complete[t])]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        columns = eligible + FACTOR_ETFS
        closes = weekly[columns]
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]

        mkt = returns[MARKET]
        dol = returns[CURRENCY_ETFS].mean(axis=1)
        car = returns[CARRY_LONG].mean(axis=1) - returns[CARRY_SHORT].mean(axis=1)
        design = np.column_stack(
            [np.ones(RETURN_WEEKS), mkt.to_numpy(), dol.to_numpy(), car.to_numpy()]
        )

        coefficients = np.linalg.lstsq(design, returns[eligible].to_numpy(), rcond=None)[0]
        betas = {t: float(coefficients[DOL_COLUMN, i]) for i, t in enumerate(eligible)}

        ranked = sorted(eligible, key=lambda t: (betas[t], t))
        n = len(ranked) // BUCKETS
        target = {t: -1.0 / n for t in ranked[:n]}
        target.update({t: 1.0 / n for t in ranked[-n:]})
        return target
