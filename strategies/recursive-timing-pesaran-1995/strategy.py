"""Market timing with recursively selected forecasting regressions.

Paper: Pesaran, M. H. and Timmermann, A. (1995), "Predictability of Stock
Returns: Robustness and Economic Significance", The Journal of Finance 50(4),
1201-1228. doi:10.1111/j.1540-6261.1995.tb04055.x

Rules (meta.json "rules"):
1. Decide on the last session of each month. Use the last close of each calendar
   month in the available history (up to about 700 sessions) for every series;
   the decision date is the latest month-end, t.
2. Dividend yield at month-end s: take the last 63 sessions ending at s and
   compute DY_s = 4 * ((TR_s / TR_{s-63}) / (P_s / P_{s-63}) - 1), where TR is
   ^SP500TR, P is ^GSPC and s-63 is the close 63 sessions before s.
3. Interest rates at month-end s: B_s = ^IRX close / 100 (13-week T-bill rate)
   and L_s = ^TNX close / 100 (10-year Treasury yield).
4. The five candidate predictors at month-end s are DY_s, B_s, B_{s-1}, L_s and
   L_{s-1}, where s-1 is the previous month-end.
5. The target for month-end s is the excess return of the following month:
   SPY_{s+1} / SPY_s - 1 - B_s / 12.
6. The estimation sample is every past month-end s before t for which all
   predictors and the next month's return are available (s+1 is no later than
   t). If there are fewer than 24 such observations, hold 100% BIL.
7. Estimate by ordinary least squares, each with an intercept, all 32
   regressions formed from the subsets of the five predictors, including the
   intercept-only model.
8. Select the model with the highest adjusted R-squared,
   1 - (SSR / (n - k - 1)) / (SST / (n - 1)), where k is the number of
   predictors and n the number of observations. On a tie, take the model with
   fewer predictors.
9. Forecast next month's excess return by applying the selected model's
   coefficients to the predictor values at t.
10. If the forecast is strictly positive, hold 100% SPY; otherwise hold 100%
    BIL. The index tickers always have weight 0. No shorting and no leverage.
11. The rule is expected to be out of the stock market a substantial part of the
    time, perhaps a third of months. This is our expectation, not a figure from
    the paper. (Descriptive only; nothing to implement.)

Implementation notes
* Missing closes are forward-filled before anything is computed.
* lookback = 700 sessions. The regression sample is therefore a rolling window
  of the month-ends inside it.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; there the latest close stands in for month-end t.
* Predictors are standardised with the estimation-sample mean and standard
  deviation (the forecast is unchanged). Models using a predictor with no
  variation in the sample are skipped.
* Adjusted R-squared values within 1e-12 of each other count as a tie.
* If a predictor is unavailable at t, or the target has no variation, hold BIL.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DY_SESSIONS = 63
MIN_OBS = 24
N_PREDICTORS = 5
TIE_TOL = 1e-12

# All 32 subsets of the predictor columns, smallest first, so ties keep the smaller model.
SUBSETS: list[tuple[int, ...]] = [()]
for _i in range(N_PREDICTORS):
    SUBSETS = SUBSETS + [s + (_i,) for s in SUBSETS]
SUBSETS = sorted(SUBSETS, key=len)


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^GSPC", "^SP500TR", "^IRX", "^TNX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        forecast = self._forecast(prices)
        target = "SPY" if forecast is not None and forecast > 0.0 else "BIL"
        return {t: (1.0 if t == target else 0.0) for t in self.universe}

    def _forecast(self, prices: pd.DataFrame) -> float | None:
        """Forecast of next month's excess return, or None if it cannot be made."""
        daily = prices.ffill()
        total = daily["^SP500TR"] / daily["^SP500TR"].shift(DY_SESSIONS)
        price = daily["^GSPC"] / daily["^GSPC"].shift(DY_SESSIONS)
        dividend_yield = 4.0 * (total / price - 1.0)

        # The last row of each calendar month.
        month_end = ~daily.index.to_period("M").duplicated(keep="last")
        monthly = daily.loc[month_end]
        bill = monthly["^IRX"] / 100.0
        bond = monthly["^TNX"] / 100.0
        predictors = pd.DataFrame(
            {
                "DY": dividend_yield.loc[month_end],
                "B": bill,
                "B_lag": bill.shift(1),
                "L": bond,
                "L_lag": bond.shift(1),
            }
        )
        # NaN on the last row (month t), so the sample only uses s+1 <= t.
        excess = monthly["SPY"].shift(-1) / monthly["SPY"] - 1.0 - bill / 12.0

        usable = predictors.notna().all(axis=1) & excess.notna()
        x = predictors.loc[usable].to_numpy(dtype=float)
        y = excess.loc[usable].to_numpy(dtype=float)
        now = predictors.iloc[-1].to_numpy(dtype=float)
        n = len(y)
        if n < MIN_OBS or not np.isfinite(now).all():
            return None

        sst = float(((y - y.mean()) ** 2).sum())
        if sst <= 0.0:
            return None

        varies = (x.max(axis=0) - x.min(axis=0)) > 0.0
        mean = x.mean(axis=0)
        std = np.where(varies, x.std(axis=0), 1.0)
        z = (x - mean) / std
        z_now = (now - mean) / std

        best_score = -np.inf
        best_forecast = None
        for subset in SUBSETS:
            cols = list(subset)
            k = len(cols)
            if n - k - 1 <= 0 or not all(varies[i] for i in cols):
                continue
            design = np.column_stack([np.ones(n), z[:, cols]])
            beta = np.linalg.lstsq(design, y, rcond=None)[0]
            ssr = float(((y - design @ beta) ** 2).sum())
            score = 1.0 - (ssr / (n - k - 1)) / (sst / (n - 1))
            if score > best_score + TIE_TOL:
                best_score = score
                best_forecast = float(beta[0] + z_now[cols] @ beta[1:])
        return best_forecast
