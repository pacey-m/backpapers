"""Bond factor forecasts for long-short investment-grade credit.

Paper: Konstantinov, G. S. and Humer, D. (2026), "When Factors Sleep and Wake:
The Dynamic Nature of Factor Investing in US and European Investment-Grade
Credit", The Journal of Portfolio Management. doi:10.3905/jpm.2026.090

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. The credit ETFs are VCSH, VCIT,
   VCLT, LQD and QLTA. SHY, IEF and TLT are used only to build factors and
   always have weight 0.
2. From the price history available on the decision date (up to about 700
   sessions), take the last adjusted close of each calendar month, including the
   decision date as the current month-end, and compute simple monthly returns.
3. For each month s compute three factors: level L(s) = return of IEF;
   steepness S(s) = return of TLT minus return of SHY; spread C(s) = return of
   LQD minus return of IEF.
4. Momentum factor M(s): rank the five credit ETFs on their compounded return
   over the six months s-6 to s-1. M(s) is the equal-weighted return in month s
   of the top two minus the equal-weighted return in month s of the bottom two.
   It exists only when six earlier monthly returns are available.
5. For each credit ETF separately, run an ordinary least squares regression with
   an intercept of its return in month s+1 on L(s), S(s), C(s) and M(s), using
   every month pair available in the window whose month s+1 is no later than the
   current month. Require at least 18 pairs; otherwise hold nothing.
6. The forecast for next month is the fitted intercept plus the slopes times the
   current month's four factor values.
7. Estimate each credit ETF's volatility as the standard deviation of its daily
   returns over the last 60 sessions. The score is the forecast divided by
   (daily volatility times the square root of 21).
8. Go long the two ETFs with the highest scores and short the two with the
   lowest; the middle one gets weight 0.
9. Give each of the four positions a raw weight of plus or minus 1 divided by
   its daily volatility, then multiply all four by the same number so that the
   absolute weights sum to 2. The net exposure is whatever results. Uninvested
   cash earns nothing.

Implementation notes
* Sessions where any of the eight tickers lacks a price are dropped before
  taking month-end closes and daily returns.
* The first month in the window may be partial; its last close is still a valid
  month-end. The engine's forced initial decision is not a month-end; there the
  latest close stands in for the current month-end.
* The five regressions share the same regressors, so one numpy.linalg.lstsq
  call with five target columns gives the separate OLS fits.
* Ties in both rankings (momentum and score) are broken by the order of the
  instrument list: the earlier ticker ranks higher.
* If any credit ETF's volatility is zero or NaN, nothing is held.
* Gross exposure is set a hair (1e-9) under 2 so that floating-point rounding
  cannot push it above the engine's leverage limit.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CREDIT = ["VCSH", "VCIT", "VCLT", "LQD", "QLTA"]
MOM_MONTHS = 6
MIN_PAIRS = 18
VOL_SESSIONS = 60
SCORE_DAYS = 21
LEGS = 2
GROSS = 2.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["VCSH", "VCIT", "VCLT", "LQD", "QLTA", "SHY", "IEF", "TLT"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        clean = prices[self.universe].dropna()
        month_end = clean.groupby(clean.index.to_period("M")).last()
        monthly = month_end.pct_change().iloc[1:]

        # Factors exist from the first month with six earlier returns (for M).
        n_months = len(monthly)
        n_pairs = n_months - MOM_MONTHS - 1
        if n_pairs < MIN_PAIRS:
            return flat

        credit = monthly[CREDIT].to_numpy()
        level = monthly["IEF"].to_numpy()
        steep = (monthly["TLT"] - monthly["SHY"]).to_numpy()
        spread = (monthly["LQD"] - monthly["IEF"]).to_numpy()

        momentum = np.full(n_months, np.nan)
        for s in range(MOM_MONTHS, n_months):
            past = np.prod(1.0 + credit[s - MOM_MONTHS:s], axis=0) - 1.0
            order = np.argsort(-past, kind="stable")
            momentum[s] = credit[s, order[:LEGS]].mean() - credit[s, order[-LEGS:]].mean()

        factors = np.column_stack([level, steep, spread, momentum])[MOM_MONTHS:]
        design = np.column_stack([np.ones(len(factors)), factors])
        # Pairs: factors in month s, return in month s+1 (up to the current month).
        coefs = np.linalg.lstsq(design[:-1], credit[MOM_MONTHS + 1:], rcond=None)[0]
        forecast = design[-1] @ coefs

        daily = clean[CREDIT].pct_change().iloc[-VOL_SESSIONS:]
        vol = daily.std().to_numpy()
        if not np.all(np.isfinite(vol) & (vol > 0.0)):
            return flat

        score = forecast / (vol * math.sqrt(SCORE_DAYS))
        ranked = np.argsort(-score, kind="stable")

        raw = np.zeros(len(CREDIT))
        longs = ranked[:LEGS]
        shorts = ranked[-LEGS:]
        raw[longs] = 1.0 / vol[longs]
        raw[shorts] = -1.0 / vol[shorts]
        scaled = raw * (GROSS / np.abs(raw).sum())

        result = dict(flat)
        for ticker, weight in zip(CREDIT, scaled):
            result[ticker] = float(weight)
        return result
