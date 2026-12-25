"""VAR arbitrage portfolio on size and value/growth styles.

Paper: DeMiguel, V., Nogales, F. J. and Uppal, R. (2014), "Stock Return Serial
Dependence and Out-of-Sample Portfolio Performance", Review of Financial
Studies. doi:10.1093/rfs/hhu002

Rules (meta.json "rules"):
1. Universe: IWF, IWD, IWP, IWS, IWO, IWN. Rebalance at every session's close.
2. On each decision date t, compute daily simple returns from adjusted closes
   and take the most recent 501 return vectors up to and including t, giving
   500 (previous day, next day) pairs.
3. Fit a VAR(1) by ordinary least squares, one equation per ETF: the ETF's
   return on day s is regressed on an intercept and the returns of all six ETFs
   on day s-1, using those 500 pairs.
4. Forecast each ETF's next-day return as the fitted intercept plus the fitted
   coefficients applied to the six returns of day t.
5. Subtract the equal-weighted average of the six forecasts from each forecast.
6. Set weights proportional to these demeaned forecasts, scaled so that the sum
   of absolute weights is 2.0 (100% of NAV long and 100% short, net zero).
7. If there are fewer than 501 daily returns for all six ETFs, or all demeaned
   forecasts are zero, hold no positions.

Implementation notes
* Rows with any missing return are dropped before the last 501 are taken. If
  the decision date's own return vector is missing, rule 4 cannot be applied
  and no positions are held.
* The six equations share the same regressors, so they are solved in one
  least-squares call with a 500 x 7 design matrix.
* "All demeaned forecasts are zero" is tested with a tiny tolerance on their
  absolute sum, so that floating-point noise is not scaled up into positions.
* lookback = 510 sessions: 501 returns need 502 prices, plus a small margin.
* New target weights are returned on every session. The engine executes them at
  the close of a later session (EXEC_LAG).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RETURNS = 501
GROSS = 2.0
ZERO_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = ["IWF", "IWD", "IWP", "IWS", "IWO", "IWN"]
    rebalance = "D"
    lookback = 510

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]
        returns = closes.pct_change(fill_method=None).dropna(how="any")
        if len(returns) < N_RETURNS or returns.index[-1] != closes.index[-1]:
            return {}

        window = returns.iloc[-N_RETURNS:].to_numpy(dtype=float)
        lagged = window[:-1]
        design = np.column_stack([np.ones(len(lagged)), lagged])
        targets = window[1:]
        coefs = np.linalg.lstsq(design, targets, rcond=None)[0]

        latest = np.concatenate([[1.0], window[-1]])
        forecast = latest @ coefs
        demeaned = forecast - forecast.mean()

        total = float(np.abs(demeaned).sum())
        if not np.isfinite(total) or total <= ZERO_TOL:
            return {}

        target = GROSS * demeaned / total
        return {ticker: float(w) for ticker, w in zip(self.universe, target)}
