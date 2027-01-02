"""Variance risk premium level and slope forecast of the S&P 500.

Paper: Li, J. and Zinna, G. (2017), "The Variance Risk Premium: Components, Term
Structures, and Stock Return Predictability", Journal of Business and Economic
Statistics. doi:10.1080/07350015.2016.1191502

Rules (meta.json "rules"):
1. Decide on the last session of each month and hold the position until the next
   month-end. The forecast horizon is one month, using non-overlapping monthly
   observations.
2. The quantity forecast is the S&P 500's monthly excess return: SPY's month-end
   to month-end return minus BIL's return over the same month (BIL as the
   risk-free proxy is our choice).
3. 1-month variance risk premium at a month-end: annualised realised variance of
   SPY over the last 21 sessions (252/21 times the sum of squared daily log
   returns) minus (^VIX close / 100) squared. It is usually negative. Using
   trailing realised variance as the expected variance, and VIX as the variance
   swap rate, is our choice.
4. The forecast uses both the level and the term slope of the premium. The
   6-month premium is 252/126 times the sum of SPY's squared daily log returns
   over the last 126 sessions, minus (^VIX6M close / 100) squared. The level
   predictor is the 1-month premium and the slope predictor is the 6-month
   premium minus the 1-month premium (these exact definitions are our choice).
5. At each decision, run an ordinary least squares regression with an intercept
   of month s+1's excess return on the level and slope at month-end s (putting
   both in one regression is our choice). Use every completed pair in the
   available price history (about 700 sessions, at least 24 pairs required), with
   both predictors demeaned and standardised over that estimation sample. The
   rolling window and minimum count are our choice.
6. Apply the fitted coefficients to the current level and slope, standardised
   with the same means and standard deviations. If the forecast excess return is
   above zero, hold SPY at +100% of NAV; otherwise hold it at -100%. With fewer
   than 24 pairs, hold nothing. BIL, ^VIX and ^VIX6M always have zero weight
   (the trading rule is our choice).

Implementation notes
* Month-ends are the last session of each calendar month in the window; the
  decision date is the latest one. A month-end is used only if it has 126 daily
  SPY log returns up to and including it and valid ^VIX and ^VIX6M closes (index
  gaps are forward-filled by at most 5 sessions).
* The engine's one forced initial decision is not a month-end. There the latest
  close supplies the current predictors, but the unfinished month is not used as
  a training response, since that pair is not completed.
* If a predictor has zero standard deviation, or the current predictors are
  missing, nothing is held.
* lookback = 700 sessions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 21
LONG_WINDOW = 126
SESSIONS_PER_YEAR = 252.0
MIN_PAIRS = 24
MAX_INDEX_GAP = 5
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^VIX", "^VIX6M"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        squared = np.log(prices["SPY"]).diff() ** 2
        rv_short = squared.rolling(SHORT_WINDOW).sum() * SESSIONS_PER_YEAR / SHORT_WINDOW
        rv_long = squared.rolling(LONG_WINDOW).sum() * SESSIONS_PER_YEAR / LONG_WINDOW
        vix = prices["^VIX"].ffill(limit=MAX_INDEX_GAP)
        vix6m = prices["^VIX6M"].ffill(limit=MAX_INDEX_GAP)
        vrp_short = rv_short - (vix / 100.0) ** 2
        vrp_long = rv_long - (vix6m / 100.0) ** 2

        daily = pd.DataFrame(
            {
                "spy": prices["SPY"],
                "bil": prices["BIL"],
                "level": vrp_short,
                "slope": vrp_long - vrp_short,
            }
        )
        monthly = daily.groupby(daily.index.to_period("M")).tail(1)

        # Response of the pair starting at month-end s: excess return of month s+1.
        excess = monthly["spy"].pct_change() - monthly["bil"].pct_change()
        if not ctx.is_month_end:
            excess.iloc[-1] = np.nan  # the current month is not complete
        sample = monthly[["level", "slope"]].assign(response=excess.shift(-1)).dropna()
        if len(sample) < MIN_PAIRS:
            return flat

        predictors = sample[["level", "slope"]]
        mean = predictors.mean()
        std = predictors.std()
        current = monthly[["level", "slope"]].iloc[-1]
        if not (std > 0.0).all() or current.isna().any():
            return flat

        design = np.column_stack(
            [np.ones(len(sample)), ((predictors - mean) / std).to_numpy()]
        )
        coef = np.linalg.lstsq(design, sample["response"].to_numpy(), rcond=None)[0]
        z_now = ((current - mean) / std).to_numpy()
        forecast = float(coef[0] + coef[1:] @ z_now)
        if not np.isfinite(forecast):
            return flat

        return {**flat, "SPY": POSITION if forecast > 0.0 else -POSITION}
