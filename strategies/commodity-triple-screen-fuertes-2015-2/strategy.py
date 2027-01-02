"""Commodity futures triple screen: momentum, term structure and idiosyncratic volatility.

Paper: Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity
Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility",
Journal of Futures Markets 35(3), 274-297. doi:10.1002/fut.21656

Rules (meta.json "rules"):
1. Universe: 21 commodity futures (CL, HO, RB, NG, GC, SI, HG, PL, PA, ZC, ZW,
   ZS, ZM, ZL, LE, GF, HE, KT, YO, CJ, TT), front contract, daily returns.
   Decide on the last session of each month. Four ranking windows R = 1, 3, 6 and
   12 months are processed separately. A window of R months covers the daily
   observations after the month-end R months earlier up to and including the
   decision date. A market takes part for a given R only if it has returns and
   roll yields covering that window.
2. Momentum signal: each market's compounded return over the R-month window, with
   no month skipped.
3. Term-structure signal: the average of each market's daily roll yield (front
   against next contract, positive in backwardation) over the R-month window.
4. Commodity market factor standing in for the S&P-GSCI: on each day, a weighted
   average of futures returns with fixed relative weights CL 49, HO 11, RB 4.5,
   NG 4.5, HG 3.5, GC 3, SI 0.5, ZC 4, ZW 4, ZS 2.5, TT 1.2, YO 2, KT 0.8,
   CJ 0.3, LE 2.8, GF 0.5, HE 1.5, and zero for PL, PA, ZM and ZL. The weights are
   divided by the sum of those of the markets that have a return that day.
5. Idiosyncratic-volatility signal: for each market, regress its daily returns in
   the R-month window on a constant and the factor of rule 4 by ordinary least
   squares. The signal is the standard deviation of the residuals.
6. Scoring, for each R: with N eligible markets, give each market a rank score
   from 1 to N on each of the three signals. N goes to the highest momentum, the
   highest average roll yield and the lowest idiosyncratic volatility. The total
   score is the sum of the three ranks.
7. Portfolio, for each R: go long the fifth of markets with the highest total
   score and short the fifth with the lowest, n = round(N/5) markets per side.
   Each long has weight +0.5/n and each short -0.5/n. Markets tied on total score
   at a cut-off share the remaining places and their weight equally.
8. Final target weight of each market: the simple average of its weights in the
   four portfolios (R = 1, 3, 6, 12). Hold for one month, then repeat.

Implementation notes
* Returns are daily percentage changes of the settlement series, with no forward
  fill: a day without a price (and the day after it) has no return.
* The window starts after the last session of the calendar month R months before
  the decision month. The engine's forced first decision, which is not a
  month-end, uses the same start, so its windows are slightly longer.
* Eligibility: a price at or before the window start, and at least 80% of the
  window's sessions with both a return and a roll yield. The roll yield average
  uses the days that have one; the regression uses the days that have a return.
* The standard deviation of the residuals uses ddof = 1.
* Exact ties within one signal get average ranks. The top and bottom cuts are
  applied separately and netted if a market is in both.
* A portfolio with fewer than 10 eligible markets is flat; the final weight is
  still the sum of the four portfolios' weights divided by 4.
* lookback = 280 sessions covers the 12-month window and its starting month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RANKING_MONTHS = (1, 3, 6, 12)
MIN_COVERAGE = 0.80
MIN_MARKETS = 10
FRACTION_DIVISOR = 5
SIDE_WEIGHT = 0.5
FACTOR_WEIGHTS = {
    "CL=F": 49.0, "HO=F": 11.0, "RB=F": 4.5, "NG=F": 4.5, "HG=F": 3.5, "GC=F": 3.0,
    "SI=F": 0.5, "ZC=F": 4.0, "ZW=F": 4.0, "ZS=F": 2.5, "TT=F": 1.2, "YO=F": 2.0,
    "KT=F": 0.8, "CJ=F": 0.3, "LE=F": 2.8, "GF=F": 0.5, "HE=F": 1.5,
    "PL=F": 0.0, "PA=F": 0.0, "ZM=F": 0.0, "ZL=F": 0.0,
}


def _residual_vol(returns: np.ndarray, factor: np.ndarray) -> float:
    """Standard deviation of the OLS residuals of returns on a constant and the factor."""
    ok = np.isfinite(returns) & np.isfinite(factor)
    if ok.sum() < 3:
        return float("nan")
    y = returns[ok] - returns[ok].mean()
    x = factor[ok] - factor[ok].mean()
    var = float(x @ x)
    if var <= 0.0:
        return float("nan")
    beta = float(x @ y) / var
    return float(np.std(y - beta * x, ddof=1))


def _side(total: pd.Series, n: int) -> pd.Series:
    """Weights (positive) of the n highest scores; ties at the cut-off share the places left."""
    cutoff = total.sort_values(ascending=False).iloc[n - 1]
    above = total > cutoff
    tied = total == cutoff
    share = (n - int(above.sum())) / int(tied.sum())
    return (above.astype(float) + tied.astype(float) * share) * (SIDE_WEIGHT / n)


def _portfolio(returns: pd.DataFrame, roll: pd.DataFrame, factor: pd.Series,
               priced_at_start: pd.Series) -> pd.Series | None:
    """Long-short weights for one ranking window, or None if too few markets are eligible."""
    both = returns.notna() & roll.notna()
    covered = (both.sum() >= MIN_COVERAGE * len(returns)) & priced_at_start

    momentum = (1.0 + returns).prod() - 1.0
    carry = roll.mean()
    factor_values = factor.to_numpy()
    ivol = pd.Series({t: _residual_vol(returns[t].to_numpy(), factor_values) for t in returns.columns})

    signals = pd.DataFrame({"momentum": momentum, "carry": carry, "ivol": ivol})
    signals = signals[covered].replace([np.inf, -np.inf], np.nan).dropna()
    count = len(signals)
    if count < MIN_MARKETS:
        return None

    total = (signals["momentum"].rank(method="average")
             + signals["carry"].rank(method="average")
             + signals["ivol"].rank(method="average", ascending=False))
    n = round(count / FRACTION_DIVISOR)
    return _side(total, n) - _side(-total, n)


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "HO=F", "RB=F", "NG=F", "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZW=F", "ZS=F", "ZM=F", "ZL=F", "LE=F", "GF=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if ctx.carry_history is None:
            return flat

        closes = prices[self.universe]
        returns = closes.pct_change()
        roll = ctx.carry_history.reindex(index=closes.index, columns=self.universe)

        factor_weights = pd.Series(FACTOR_WEIGHTS)[self.universe]
        weight_present = returns.notna().mul(factor_weights, axis=1).sum(axis=1)
        factor = returns.fillna(0.0).mul(factor_weights, axis=1).sum(axis=1) / weight_present.where(weight_present > 0.0)

        months = closes.index.to_period("M")
        decision_month = ctx.date.to_period("M")
        combined = pd.Series(0.0, index=self.universe)
        for ranking_months in RANKING_MONTHS:
            earlier = closes.index[months <= decision_month - ranking_months]
            if len(earlier) == 0:
                continue
            start = earlier[-1]
            window = closes.index > start
            priced_at_start = closes.loc[:start].notna().any()
            sleeve = _portfolio(returns.loc[window], roll.loc[window], factor.loc[window], priced_at_start)
            if sleeve is not None:
                combined = combined.add(sleeve.reindex(self.universe, fill_value=0.0))

        combined = combined / len(RANKING_MONTHS)
        return {t: float(combined[t]) for t in self.universe}
