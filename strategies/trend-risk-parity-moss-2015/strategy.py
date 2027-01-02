"""Risk parity with a 10-month trend filter: equities, government bonds, commodities and REITs.

Paper: Moss, A., Clare, A., Thomas, S. and Seaton, J. (2015), "Trend Following
and Momentum Strategies for Global REITs", Journal of Real Estate Portfolio
Management 21(1), 21-31. doi:10.1080/10835547.2015.12089969

Rules (meta.json "rules"):
1. Use four asset-class sleeves built from adjusted (total-return) closes:
   developed equities = URTH; global government bonds = a composite whose
   monthly return is 40% of GOVT's plus 60% of BWX's monthly return, chained
   into an index (the 40/60 split is our choice); commodities = DJP; global
   REITs = REET. BIL stands for US Treasury bills.
2. At the last session of each month, take the month-end closes (for bonds, the
   composite index) and compute each sleeve's volatility as the standard
   deviation of its last 12 monthly returns, including the month just ended
   (monthly returns for the one-year window is our reading of the paper's
   monthly data).
3. Give each of the four sleeves a risk-parity weight equal to 1/volatility
   divided by the sum of 1/volatility over all four sleeves. The weights sum to
   100%, with no leverage and no volatility target. Volatility is that of the
   asset itself, not of its trend-filtered return series (our choice).
4. For each sleeve, compute the simple average of its last 10 month-end values,
   including the current one. The sleeve is in an uptrend if its current
   month-end value is above that average, and in a downtrend otherwise.
5. A sleeve in an uptrend is held at its risk-parity weight (the bond weight is
   split 40% into GOVT and 60% into BWX). The weight of a sleeve in a downtrend
   goes into BIL and is not redistributed to the other sleeves.
6. Repeat at every month-end. The portfolio is long only, with no short
   positions, stops or other filters. Stay in cash until every sleeve has 13
   month-end values.

Implementation notes
* A month-end value is the last close of each calendar month in the window; the
  decision date's close is the latest one. (The engine's one forced initial
  decision is usually not a month-end; there the latest close stands in for it.)
* The volatility is the sample standard deviation (ddof=1) of the 12 monthly
  returns, not annualised (only relative volatilities matter).
* A value exactly equal to its average counts as a downtrend.
* "Stay in cash" means all weights are zero (not BIL). The same applies if any
  sleeve has a zero or undefined volatility.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = "URTH"
US_BONDS = "GOVT"
INTL_BONDS = "BWX"
COMMODITIES = "DJP"
REITS = "REET"
BILLS = "BIL"

US_BOND_SHARE = 0.40
INTL_BOND_SHARE = 0.60
VOL_MONTHS = 12
SMA_MONTHS = 10


class Strategy(BaseStrategy):
    universe = [EQUITY, US_BONDS, INTL_BONDS, COMMODITIES, REITS, BILLS]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        window = month_end[[EQUITY, US_BONDS, INTL_BONDS, COMMODITIES, REITS]].iloc[-(VOL_MONTHS + 1):]
        if len(window) < VOL_MONTHS + 1 or bool(window.isna().any().any()):
            return cash

        bond_returns = window[[US_BONDS, INTL_BONDS]].pct_change().iloc[1:]
        composite_returns = (US_BOND_SHARE * bond_returns[US_BONDS]
                             + INTL_BOND_SHARE * bond_returns[INTL_BONDS])
        bond_index = np.concatenate(([1.0], np.cumprod(1.0 + composite_returns.to_numpy())))

        sleeves = pd.DataFrame(
            {
                "equity": window[EQUITY].to_numpy(),
                "bonds": bond_index,
                "commodities": window[COMMODITIES].to_numpy(),
                "reits": window[REITS].to_numpy(),
            },
            index=window.index,
        )

        volatility = sleeves.pct_change().iloc[1:].std(ddof=1)
        if not bool((np.isfinite(volatility) & (volatility > 0.0)).all()):
            return cash

        inverse = 1.0 / volatility
        risk_parity = inverse / inverse.sum()
        uptrend = sleeves.iloc[-1] > sleeves.iloc[-SMA_MONTHS:].mean()
        held = risk_parity.where(uptrend, 0.0)

        return {
            EQUITY: float(held["equity"]),
            US_BONDS: float(US_BOND_SHARE * held["bonds"]),
            INTL_BONDS: float(INTL_BOND_SHARE * held["bonds"]),
            COMMODITIES: float(held["commodities"]),
            REITS: float(held["reits"]),
            BILLS: float(risk_parity.where(~uptrend, 0.0).sum()),
        }
