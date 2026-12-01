"""Commodity momentum and low idiosyncratic volatility screen (triple-screen proxy).

Paper: Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity
Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility",
Journal of Futures Markets 35(3), 274-297. doi:10.1002/fut.21656

Rules (meta.json "rules"):
1. Universe of tradable ETFs: USO, UNG, UGA, GLD, SLV, PPLT, PALL, CPER, CORN,
   WEAT, SOYB, CANE. GSG is a signal-only factor and always gets weight 0.
2. Rebalance on the last NYSE session of each month.
3. Momentum signal: for each tradable ETF, divide its close on the current
   month-end by its close on the month-end 12 months earlier, then subtract 1.
   Month-end closes are the closes on the last session of each calendar month
   in the price window.
4. Idiosyncratic volatility signal: over the last 252 sessions, take daily
   simple returns of each tradable ETF and of GSG. Regress the ETF's daily
   returns on GSG's daily returns with OLS, including an intercept. The signal
   is the standard deviation of the regression residuals, with ddof=2.
5. An ETF is eligible on a rebalance date only if it has a valid close for the
   momentum lookback and complete returns for the full 252-session window.
6. Scoring: with N eligible ETFs, give a momentum score from 1 (lowest 12-month
   return) to N (highest). Give an IVol score from 1 (highest idiosyncratic
   volatility) to N (lowest). Ties within a signal get average ranks. Total
   score is the momentum score plus the IVol score.
7. Sort eligible ETFs by total score. Break ties in total score by the higher
   momentum score, then alphabetically by ticker.
8. Long the 3 ETFs with the highest total score at +1/6 of NAV each.
9. Short the 3 ETFs with the lowest total score at -1/6 of NAV each.
10. All other ETFs and GSG get weight 0. Net exposure 0, gross exposure 1; the
    remaining capital is collateral earning the T-bill rate.
11. If fewer than 6 ETFs are eligible, hold no positions (all cash).

Implementation notes
* Month-end closes are the closes on the last session of each calendar month in
  the window (a NaN there counts as "no valid close"). The decision date is the
  current month-end, also on the engine's forced first decision, which is not a
  real month-end. The momentum base is the month-end of the calendar month 12
  months before the decision date's month; if it is missing, the ETF is
  ineligible.
* IVol uses the last 253 closes (252 daily returns). If any ETF or GSG return
  in the window is missing, or GSG returns have zero variance, the affected ETFs
  are ineligible.
* Ambiguity in rule 7: one ordering is built (total desc, momentum score desc,
  ticker asc). The first 3 are long and the last 3 are short.
* lookback = 320 sessions covers 13 calendar months of month-ends and the
  253-row IVol window.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADABLE = ["USO", "UNG", "UGA", "GLD", "SLV", "PPLT", "PALL", "CPER",
            "CORN", "WEAT", "SOYB", "CANE"]
FACTOR = "GSG"
MOM_MONTHS = 12
IVOL_WINDOW = 252
N_LEG = 3
LEG_WEIGHT = 1.0 / 6.0


def _momentum(prices: pd.DataFrame) -> dict[str, float]:
    periods = prices.index.to_period("M")
    last_rows = prices.index.to_series().groupby(periods).max()
    month_end = prices.loc[last_rows.to_numpy()]
    month_end.index = last_rows.index
    current_period = periods[-1]
    base_period = current_period - MOM_MONTHS
    if base_period not in month_end.index:
        return {}
    out: dict[str, float] = {}
    for t in TRADABLE:
        now = month_end.loc[current_period, t]
        base = month_end.loc[base_period, t]
        if pd.notna(now) and pd.notna(base) and base > 0:
            val = float(now) / float(base) - 1.0
            if math.isfinite(val):
                out[t] = val
    return out


def _ivol(prices: pd.DataFrame) -> dict[str, float]:
    if len(prices) < IVOL_WINDOW + 1:
        return {}
    window = prices.iloc[-(IVOL_WINDOW + 1):]
    rets = (window / window.shift(1) - 1.0).iloc[1:]
    x = rets[FACTOR].to_numpy(dtype=float)
    if not np.all(np.isfinite(x)):
        return {}
    x_dev = x - x.mean()
    sxx = float((x_dev ** 2).sum())
    if sxx <= 0.0:
        return {}
    out: dict[str, float] = {}
    for t in TRADABLE:
        y = rets[t].to_numpy(dtype=float)
        if not np.all(np.isfinite(y)):
            continue
        beta = float((x_dev * (y - y.mean())).sum()) / sxx
        alpha = float(y.mean()) - beta * float(x.mean())
        resid = y - (alpha + beta * x)
        val = math.sqrt(float((resid ** 2).sum()) / (len(y) - 2))
        if math.isfinite(val):
            out[t] = val
    return out


class Strategy(BaseStrategy):
    universe = TRADABLE + [FACTOR]
    rebalance = "M"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        result = {t: 0.0 for t in self.universe}
        mom = _momentum(prices)
        ivol = _ivol(prices)
        eligible = sorted(t for t in TRADABLE if t in mom and t in ivol)
        if len(eligible) < 2 * N_LEG:
            return result

        mom_s = pd.Series({t: mom[t] for t in eligible})
        ivol_s = pd.Series({t: ivol[t] for t in eligible})
        mom_score = mom_s.rank(method="average", ascending=True)
        ivol_score = ivol_s.rank(method="average", ascending=False)
        total = mom_score + ivol_score

        ordered = sorted(
            eligible,
            key=lambda t: (-float(total[t]), -float(mom_score[t]), t),
        )
        for t in ordered[:N_LEG]:
            result[t] = LEG_WEIGHT
        for t in ordered[-N_LEG:]:
            result[t] = -LEG_WEIGHT
        return result
