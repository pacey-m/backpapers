"""VAR lead-lag arbitrage across major cryptocurrencies.

Paper: DeMiguel, V., Nogales, F. J. and Uppal, R. (2014), "Stock Return Serial
Dependence and Out-of-Sample Portfolio Performance", Review of Financial
Studies. doi:10.1093/rfs/hhu002

Rules (meta.json "rules"):
1. Trade on the crypto calendar: decide at the close of every calendar day
   (24:00 UTC) using BTC-USD, ETH-USD, LTC-USD, XRP-USD, BCH-USD and ADA-USD.
2. Take the most recent 252 dates, up to and including the decision date, on
   which all six coins have a closing price. Compute 251 simple daily returns
   for each coin from consecutive dates in this set.
3. If fewer than 252 such dates exist, or any of the six coins has no close on
   the decision date, set all weights to zero.
4. Estimate a first-order vector autoregression by ordinary least squares on the
   250 observation pairs: for each coin, regress its return on day s on an
   intercept and the returns of all six coins on day s-1.
5. Forecast each coin's next-day return as the estimated intercept plus the
   estimated coefficients applied to the six returns of the latest day (the
   decision date).
6. Subtract the equal-weighted average of the six forecasts from each forecast.
7. Set each coin's weight to its demeaned forecast divided by the sum of the
   absolute demeaned forecasts across the six coins. Gross exposure is therefore
   100% of NAV, about 50% long and 50% short, with zero net exposure.
8. If the sum of absolute demeaned forecasts is zero or any forecast is not
   finite, set all weights to zero.
9. Re-estimate the model and reset the weights every day. No thresholds,
   shrinkage or position caps are applied, and unused capital stays in cash.

Implementation notes
* Rows with any missing close are dropped (no forward-filling) before the last
  252 are taken, so a return can span more than one calendar day across a gap.
* lookback = 260 days leaves room for up to 8 incomplete rows in the window. With
  more than that, fewer than 252 complete dates are visible and the strategy is
  flat.
* A non-finite return (which would make the regression undefined) also gives
  zero weights.
* The engine fills orders at the close of the session after the decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD", "ADA-USD"]
N_DATES = 252


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD", "ADA-USD"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {coin: 0.0 for coin in COINS}

        closes = prices[COINS]
        if not bool(closes.iloc[-1].notna().all()):
            return flat
        complete = closes.dropna()
        if len(complete) < N_DATES:
            return flat

        window = complete.iloc[-N_DATES:].to_numpy(dtype=float)
        returns = window[1:] / window[:-1] - 1.0
        if not bool(np.isfinite(returns).all()):
            return flat

        # VAR(1): returns on day s against an intercept and all returns on day s-1.
        lagged = returns[:-1]
        regressors = np.column_stack([np.ones(len(lagged)), lagged])
        responses = returns[1:]
        coefficients = np.linalg.lstsq(regressors, responses, rcond=None)[0]

        latest = np.concatenate([[1.0], returns[-1]])
        forecast = latest @ coefficients
        if not bool(np.isfinite(forecast).all()):
            return flat

        demeaned = forecast - forecast.mean()
        gross = float(np.abs(demeaned).sum())
        if not np.isfinite(gross) or gross <= 0.0:
            return flat

        return {coin: float(value / gross) for coin, value in zip(COINS, demeaned)}
