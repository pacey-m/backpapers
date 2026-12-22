"""Bitcoin HAR volatility forecast timing.

Paper: Aradi, B. and Petnehazi, G. (2026), "From noise to macro fear: the
emergence of predictability in bitcoin volatility", China Finance Review
International. doi:10.1108/cfri-02-2026-0091

Rules (meta.json "rules"):
1. Daily at each UTC close, compute r_t = log return of BTC-USD close.
2. Define the daily volatility proxy d_t = log(|r_t| + 0.0005), the weekly proxy
   w_t = log(sqrt(mean of r^2 over the last 5 days)) and the monthly proxy
   m_t = log(sqrt(mean of r^2 over the last 22 days)).
3. Target y_t = log(sqrt(mean of r^2 over days t+1..t+5)). Fit OLS
   y = a + b1*mean(d over last 3 days) + b2*w + b3*m using only rows whose
   target is fully known at the decision date, over the last 500 available rows
   (about 500 days).
4. Forecast F_t from the current regressors. Compare F_t with the median of the
   in-sample fitted values over the last 365 days.
5. If F_t is below that median, target weight is +1.0 BTC-USD (long).
   Otherwise the weight is 0 (cash).
6. Expected to be in cash roughly half the time. No shorting and no leverage.
   Rebalance daily; the order fills at the next close.

Implementation notes
* A training row s is used only if its target window s+1..s+5 ends on or before
  the decision date, so the newest training row is five days before t.
* "The last 365 days" of fitted values is read as the 365 most recent training
  rows (crypto has one row per calendar day).
* Rows whose regressors or target are not finite (e.g. log(0) after five days of
  exactly zero returns) are dropped. With fewer than 150 usable training rows, or
  a non-finite current forecast, the strategy holds cash.
* lookback = 540 days: 500 training rows + 5 forward days + 22 days for the
  monthly proxy + 1 price for the first return, with a little slack.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
D_OFFSET = 0.0005
D_AVG = 3
WEEK = 5
MONTH = 22
HORIZON = 5
FIT_ROWS = 500
MEDIAN_ROWS = 365
MIN_ROWS = 150


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        r = np.log(close).diff().iloc[1:]
        r2 = r ** 2

        d_bar = np.log(r.abs() + D_OFFSET).rolling(D_AVG).mean()
        w = np.log(np.sqrt(r2.rolling(WEEK).mean()))
        m = np.log(np.sqrt(r2.rolling(MONTH).mean()))
        y = np.log(np.sqrt(r2.rolling(HORIZON).mean())).shift(-HORIZON)

        X = pd.DataFrame({"d": d_bar, "w": w, "m": m}).replace([np.inf, -np.inf], np.nan)
        current = X.iloc[-1] if len(X) else None
        if current is None or not np.isfinite(current.to_numpy(dtype=float)).all():
            return {TICKER: 0.0}

        data = X.assign(y=y.replace([np.inf, -np.inf], np.nan)).dropna()
        data = data.iloc[-FIT_ROWS:]
        if len(data) < MIN_ROWS:
            return {TICKER: 0.0}

        design = np.column_stack([np.ones(len(data)), data[["d", "w", "m"]].to_numpy(dtype=float)])
        beta, *_ = np.linalg.lstsq(design, data["y"].to_numpy(dtype=float), rcond=None)
        fitted = design @ beta
        threshold = float(np.median(fitted[-MEDIAN_ROWS:]))

        forecast = float(beta[0] + current.to_numpy(dtype=float) @ beta[1:])
        if not (np.isfinite(forecast) and np.isfinite(threshold)):
            return {TICKER: 0.0}
        return {TICKER: 1.0 if forecast < threshold else 0.0}
