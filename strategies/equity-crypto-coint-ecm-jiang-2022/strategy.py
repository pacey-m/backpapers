"""Equity-Bitcoin cointegration error-correction trade.

Paper: Jiang, X., Rodriguez, I. M. and Zhang, Q. (2022), "Macroeconomic
fundamentals and cryptocurrency prices: A common trend approach", Financial
Management. doi:10.1111/fima.12412
(Implemented from the abstract only; the paper does not state a trading rule.)

Rules (meta.json "rules"):
1. Decision every session (D) using the last 250 sessions of adjusted closes of
   GBTC and SPY (both must have 250 valid observations).
2. Fit an OLS regression of log(GBTC) on a constant and log(SPY) over that
   250-session window. Compute the residuals over the window and the z-score of
   today's residual, using the window mean and standard deviation of the
   residuals (the mean is zero by construction).
3. Entry: if flat and z < -1.0, go long GBTC with weight +1.0. If flat and
   z > +1.0, go short GBTC with weight -1.0.
4. Exit: close a long when z >= 0. Close a short when z <= 0. Otherwise keep the
   current position (no change). If z crosses from one side beyond the opposite
   threshold on the same day, apply the exit first and then the entry rule.
5. SPY always has weight 0. Cash earns nothing. The strategy is expected to be
   flat a substantial part of the time, roughly 40-60%.

Implementation notes
* The current position is read from ctx.holdings (its sign: long, short or flat),
  so no state is kept between calls.
* Rows where either series is missing or non-positive are dropped; if fewer than
  250 joint observations remain, or the residual (or log SPY) variance is zero,
  nothing changes (return None). Before 250 joint observations exist the
  strategy is therefore flat.
* The residual standard deviation is the sample standard deviation (ddof=1).
* Signals are checked on daily closes only; on days where no entry or exit fires
  the function returns None, so the position is kept and drifts with its price.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
ENTRY_Z = 1.0
EXIT_Z = 0.0
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["GBTC", "SPY"]
    rebalance = "D"
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        data = prices[["GBTC", "SPY"]].dropna()
        data = data[(data["GBTC"] > 0) & (data["SPY"] > 0)].iloc[-WINDOW:]
        if len(data) < WINDOW:
            return None

        y = np.log(data["GBTC"].to_numpy(dtype=float))
        x = np.log(data["SPY"].to_numpy(dtype=float))
        x_dev = x - x.mean()
        var_x = float((x_dev ** 2).sum())
        if var_x <= 0.0:
            return None
        beta = float((x_dev * (y - y.mean())).sum()) / var_x
        alpha = float(y.mean()) - beta * float(x.mean())
        resid = y - alpha - beta * x
        sd = float(resid.std(ddof=1))
        if not np.isfinite(sd) or sd <= 0.0:
            return None
        z = (float(resid[-1]) - float(resid.mean())) / sd
        if not np.isfinite(z):
            return None

        held = ctx.holdings.get("GBTC", 0.0)
        pos = 1 if held > 0 else (-1 if held < 0 else 0)

        new_pos = pos
        if pos > 0 and z >= EXIT_Z:
            new_pos = 0
        elif pos < 0 and z <= EXIT_Z:
            new_pos = 0
        if new_pos == 0:
            if z < -ENTRY_Z:
                new_pos = 1
            elif z > ENTRY_Z:
                new_pos = -1

        if new_pos == pos:
            return None
        return {"GBTC": float(new_pos) * POSITION, "SPY": 0.0}
