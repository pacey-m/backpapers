"""Index-hedged convertible bond discount trade.

Paper: Lyu, Q. (2026), "The Impact of Institutional Constraints on Arbitrage
Behavior: A Case Study of Guangda Convertible Bond", Advances in Economics and
Management Research 18, 116-122. doi:10.56028/aemr.18.1.116-122.2026
(The trading rule is our own construction from the paper's limited-hedging idea.)

Rules (meta.json "rules"):
1. Use daily simple returns from adjusted closes of CWB, SPY and IEF. Decide
   every session.
2. Valuation regression: take the 60 most recent daily returns (ending today) as
   the measurement window. On the 252 daily returns immediately before that
   window, run an ordinary least squares regression of CWB returns on a
   constant, SPY returns and IEF returns.
3. Gap: over the 60-session measurement window, sum the CWB return minus the
   fitted value (constant plus both slopes times that day's SPY and IEF returns).
   Divide this sum by the regression's residual standard deviation (degrees of
   freedom 252 - 3) times the square root of 60. Call the result z.
4. Entry: if no position is held and z <= -1.0, go long CWB with a weight of
   +1.0 and short SPY with a weight of -h.
5. Hedge ratio h: the SPY slope from the same three-term regression run on the
   252 most recent daily returns (ending today), limited to the range 0 to 1.
6. Exit: if a position is held and z >= 0, set all weights to zero.
7. While a position is held and there is no exit, on the last session of each
   week reset CWB to +1.0 and SPY to -h using the current h. On all other days
   make no change.
8. IEF always has weight 0. Capital not used stays in cash. The strategy is
   expected to be flat most of the time.

Implementation notes
* 312 daily returns (313 closes) are needed; with fewer, or with a missing price
  among them, nothing is held.
* "A position is held" means CWB has a non-zero weight in ctx.holdings.
* The entry uses the current h whatever the weekday. An exit and a new entry
  cannot happen on the same session.
* The last session of the week is ctx.is_week_end.
* If the residual standard deviation is zero, z is undefined and nothing changes.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ESTIMATION_DAYS = 252
GAP_DAYS = 60
N_PARAMS = 3
ENTRY_Z = -1.0
EXIT_Z = 0.0
CWB_WEIGHT = 1.0
MIN_HEDGE = 0.0
MAX_HEDGE = 1.0
CLOSES_NEEDED = ESTIMATION_DAYS + GAP_DAYS + 1


def _design(returns: pd.DataFrame) -> np.ndarray:
    """Regressors: constant, SPY return, IEF return."""
    return np.column_stack(
        [np.ones(len(returns)), returns["SPY"].to_numpy(), returns["IEF"].to_numpy()]
    )


def _ols(returns: pd.DataFrame) -> np.ndarray:
    """OLS coefficients of CWB returns on the constant, SPY and IEF."""
    coef = np.linalg.lstsq(_design(returns), returns["CWB"].to_numpy(), rcond=None)[0]
    return coef


class Strategy(BaseStrategy):
    universe = ["CWB", "SPY", "IEF"]
    rebalance = "D"
    lookback = CLOSES_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[self.universe].iloc[-CLOSES_NEEDED:]
        if len(closes) < CLOSES_NEEDED or bool(closes.isna().to_numpy().any()):
            return {}

        returns = closes.pct_change().iloc[1:]
        estimation = returns.iloc[:ESTIMATION_DAYS]
        measurement = returns.iloc[-GAP_DAYS:]

        coef = _ols(estimation)
        residuals = estimation["CWB"].to_numpy() - _design(estimation) @ coef
        residual_std = math.sqrt(
            float((residuals ** 2).sum()) / (ESTIMATION_DAYS - N_PARAMS)
        )
        if not residual_std > 0.0:
            return None

        gap = float((measurement["CWB"].to_numpy() - _design(measurement) @ coef).sum())
        z = gap / (residual_std * math.sqrt(GAP_DAYS))

        held = ctx.holdings.get("CWB", 0.0) != 0.0
        if held:
            if z >= EXIT_Z:
                return {"CWB": 0.0, "SPY": 0.0, "IEF": 0.0}
            if not ctx.is_week_end:
                return None
        elif not z <= ENTRY_Z:
            return None

        # Entry, or the weekly reset of a held position.
        slope = float(_ols(returns.iloc[-ESTIMATION_DAYS:])[1])
        hedge = min(max(slope, MIN_HEDGE), MAX_HEDGE)
        return {"CWB": CWB_WEIGHT, "SPY": -hedge, "IEF": 0.0}
