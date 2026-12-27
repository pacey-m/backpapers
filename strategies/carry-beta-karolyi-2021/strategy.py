"""Carry-trade risk premium in country equity markets (carry-factor beta sort).

Paper: Karolyi, G. A. and Wu, Y. (2021), "Is Currency Risk Priced in Global
Equity Markets?", Review of Finance. doi:10.1093/rof/rfaa026

Rules (meta.json "rules"):
1. Traded universe: the 39 country equity ETFs. The six currency ETFs FXA, FXC,
   FXY, FXF, FXE and FXB are signal-only and always have zero weight.
2. Decide on the last session of each month, using adjusted closes up to and
   including that day.
3. Build 104 non-overlapping 5-session returns ending on the decision date for
   every ETF. This uses the closes at offsets 0, 5, 10, ..., 520 sessions before
   the decision date.
4. Carry factor (CAR) for each 5-session period: the average return of FXA and
   FXC minus the average return of FXY and FXF.
5. Dollar factor (DOL) for each period: the equal-weighted average return of all
   six currency ETFs.
6. Market factor (MKT) for each period: the equal-weighted average return of the
   country ETFs that are eligible on that decision date.
7. A country ETF is eligible if it has a price at all 105 sampled dates.
8. For each eligible country ETF, run an ordinary least squares regression with
   an intercept of its 104 returns on MKT, DOL and CAR. Its signal is the
   coefficient on CAR.
9. Rank the eligible ETFs by the CAR coefficient and let n be one third of the
   number eligible, rounded down (13 when all 39 are eligible).
10. Go long the n ETFs with the highest coefficients, each at +0.5/n of NAV. Go
    short the n ETFs with the lowest coefficients, each at -0.5/n. All other ETFs
    have zero weight.
11. The portfolio is 50% long and 50% short (gross 100%, net zero) and is held
    until the next month-end.

Implementation notes
* lookback = 521 sessions, exactly the span of offsets 0 to 520. Every fifth row
  of that window gives the 105 sampled closes in chronological order.
* Missing prices are not forward-filled.
* All weights are zero if fewer than 521 sessions are available, if a currency
  ETF is missing a sampled price, or if fewer than 9 country ETFs are eligible
  (guards from the extraction notes).
* One ranking, by descending coefficient with ties in alphabetical ticker order,
  supplies both legs, so they never overlap.
* The engine's forced initial decision need not be a month-end; the same rules
  are applied to the data up to that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COUNTRY_ETFS = [
    "SPY", "EWC", "EWA", "EWH", "EWJ", "EWS", "EWG", "EWU", "EWQ", "EWI",
    "EWP", "EWL", "EWN", "EWD", "EWK", "EWO", "EIS", "ENZL", "EDEN", "EFNL",
    "ENOR", "EIRL", "EWZ", "EWW", "EWY", "EWT", "EWM", "EZA", "THD", "EPHE",
    "EIDO", "TUR", "ECH", "EPU", "EPOL", "INDA", "MCHI", "QAT", "UAE",
]
CURRENCY_ETFS = ["FXA", "FXC", "FXY", "FXF", "FXE", "FXB"]
CARRY_LONG = ["FXA", "FXC"]
CARRY_SHORT = ["FXY", "FXF"]

STEP = 5
N_RETURNS = 104
SAMPLE_ROWS = STEP * N_RETURNS + 1
MIN_ELIGIBLE = 9
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = COUNTRY_ETFS + CURRENCY_ETFS
    rebalance = "M"
    lookback = SAMPLE_ROWS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if len(prices) < SAMPLE_ROWS:
            return target

        sampled = prices.iloc[-SAMPLE_ROWS:].iloc[::STEP]
        if bool(sampled[CURRENCY_ETFS].isna().any().any()):
            return target
        eligible = [t for t in COUNTRY_ETFS if bool(sampled[t].notna().all())]
        if len(eligible) < MIN_ELIGIBLE:
            return target

        closes = sampled[eligible + CURRENCY_ETFS].to_numpy(dtype=float)
        returns = pd.DataFrame(
            closes[1:] / closes[:-1] - 1.0, columns=eligible + CURRENCY_ETFS
        )

        car = returns[CARRY_LONG].mean(axis=1) - returns[CARRY_SHORT].mean(axis=1)
        dol = returns[CURRENCY_ETFS].mean(axis=1)
        mkt = returns[eligible].mean(axis=1)

        design = np.column_stack(
            [np.ones(N_RETURNS), mkt.to_numpy(), dol.to_numpy(), car.to_numpy()]
        )
        coefficients = np.linalg.lstsq(design, returns[eligible].to_numpy(), rcond=None)[0]
        car_beta = {t: float(b) for t, b in zip(eligible, coefficients[3])}

        ranked = sorted(eligible, key=lambda t: (-car_beta[t], t))
        n = len(ranked) // 3
        for ticker in ranked[:n]:
            target[ticker] = SIDE_WEIGHT / n
        for ticker in ranked[-n:]:
            target[ticker] = -SIDE_WEIGHT / n
        return target
