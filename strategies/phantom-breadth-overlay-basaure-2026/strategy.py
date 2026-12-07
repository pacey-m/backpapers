"""Phantom Diversification Overlay (tested vs calm-only breadth).

Paper: Basaure Larrain, T. (2026), "Phantom Diversification: Tested Breadth and
Hidden Fragility in Calm Markets", The Journal of Portfolio Management.
doi:10.3905/jpm.2026.097

Rules (meta.json "rules"):
1. Universe for breadth and for the risky portfolio: SPY, IWM, EFA, EEM, VNQ,
   TLT, LQD, HYG, GLD, DBC, XLE, XLK (12 ETFs). SHY is the defensive asset.
2. Rebalance on the last session of each month. Use daily simple returns of the
   12 risky ETFs over all available history in the window, up to the last 680
   sessions.
3. Effective breadth of a correlation matrix: take its eigenvalues lambda_i
   (floor them at 1e-12), set p_i = lambda_i / sum(lambda),
   N_eff = exp(-sum(p_i * ln p_i)), and define breadth B = N_eff - 1.
4. Stress days: for each day in the window, compute SPY's trailing 21-session
   realized volatility (standard deviation of daily returns). Stress days are
   the days whose value is in the top 20% of all such values in the window.
5. Tested breadth B_tested: breadth of the Pearson correlation matrix of the 12
   ETFs' daily returns computed only on the stress days.
6. Raw breadth B_raw(t) at a month-end t: breadth of the correlation matrix of
   the last 63 daily returns ending at t.
7. Phantom share PS(t) = clip((B_raw(t) - B_tested) / B_raw(t), 0, 1). If
   B_raw(t) <= 0, set PS(t) = 0.
8. Compute PS for the current month-end and for each of the previous 24
   month-ends. Use the same B_tested, and take each raw window from data inside
   the price window.
9. Phantom signal: true when the current PS is strictly above the 80th
   percentile of the 25 PS values (current plus 24 previous).
10. Calm regime: SPY's current 63-session realized volatility is below the
    median of its rolling 63-session realized volatility over the window.
11. Allocation: if calm AND phantom signal, hold 40% of NAV in the 12 risky
    ETFs (3.33% each) and 60% in SHY. Otherwise 100% in the 12 risky ETFs at
    1/12 each and 0% in SHY.
12. Long only, fully invested, no leverage. Weights are reset to target at
    every month-end.

Implementation notes
* lookback = 681 sessions gives up to 680 daily returns. Rows with a NaN in any
  of the 12 risky ETFs are dropped before computing returns.
* Fallbacks (extraction notes): fewer than 300 return days or fewer than 30
  stress days -> base equal-weight portfolio. Fewer than 12 previous month-end
  PS values -> phantom signal false.
* Stress days: rolling 21-session vol >= its 80th percentile (numpy linear
  interpolation) among the days where the 21-session vol is defined.
* The 80th percentile of the 25 PS values uses numpy's default (linear)
  interpolation.
* Previous month-ends are the last return date of each earlier calendar month
  in the window that has at least 63 returns up to and including it; the most
  recent 24 are used. The decision date is always treated as the current
  month-end (the engine's forced first decision is not a month-end).
* If a correlation entry is undefined (a constant return series), it is set to
  0 (and the diagonal to 1) before taking eigenvalues.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RISKY = ["SPY", "IWM", "EFA", "EEM", "VNQ", "TLT", "LQD", "HYG", "GLD", "DBC", "XLE", "XLK"]
DEFENSIVE = "SHY"
MAX_RETURNS = 680
MIN_RETURNS = 300
STRESS_VOL_WINDOW = 21
STRESS_QUANTILE = 0.80
MIN_STRESS_DAYS = 30
RAW_WINDOW = 63
PAST_MONTHS = 24
MIN_PAST_MONTHS = 12
PS_PERCENTILE = 80.0
CALM_VOL_WINDOW = 63
EIG_FLOOR = 1e-12
DEFENSIVE_RISKY_SHARE = 0.40
DEFENSIVE_SHY_SHARE = 0.60


def _breadth(returns: pd.DataFrame) -> float:
    corr = returns.corr().to_numpy(dtype=float)
    corr = np.where(np.isfinite(corr), corr, 0.0)
    np.fill_diagonal(corr, 1.0)
    lam = np.maximum(np.linalg.eigvalsh(corr), EIG_FLOOR)
    p = lam / lam.sum()
    n_eff = math_exp(-float(np.sum(p * np.log(p))))
    return n_eff - 1.0


def math_exp(x: float) -> float:
    return float(np.exp(x))


def _phantom_share(b_raw: float, b_tested: float) -> float:
    if b_raw <= 0.0:
        return 0.0
    return float(min(max((b_raw - b_tested) / b_raw, 0.0), 1.0))


class Strategy(BaseStrategy):
    universe = RISKY + [DEFENSIVE]
    rebalance = "M"
    lookback = MAX_RETURNS + 1

    def _base(self) -> dict[str, float]:
        w = {t: 1.0 / len(RISKY) for t in RISKY}
        w[DEFENSIVE] = 0.0
        return w

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[RISKY].dropna(how="any")
        rets = px.pct_change().iloc[1:].iloc[-MAX_RETURNS:]
        if len(rets) < MIN_RETURNS:
            return self._base()

        # Tested breadth on stress days.
        spy = rets["SPY"]
        vol21 = spy.rolling(STRESS_VOL_WINDOW).std().dropna()
        threshold = float(np.percentile(vol21.to_numpy(), STRESS_QUANTILE * 100.0))
        stress_idx = vol21.index[vol21.to_numpy() >= threshold]
        if len(stress_idx) < MIN_STRESS_DAYS:
            return self._base()
        b_tested = _breadth(rets.loc[stress_idx])

        # Current phantom share.
        ps_now = _phantom_share(_breadth(rets.iloc[-RAW_WINDOW:]), b_tested)

        # Previous month-end phantom shares.
        positions = pd.Series(np.arange(len(rets)), index=rets.index)
        periods = rets.index.to_period("M")
        last_pos = positions.groupby(periods).last()
        current_period = periods[-1]
        past_pos = [int(p) for per, p in last_pos.items()
                    if per != current_period and p + 1 >= RAW_WINDOW]
        past_pos = past_pos[-PAST_MONTHS:]
        if len(past_pos) < MIN_PAST_MONTHS:
            phantom = False
        else:
            past_ps = [
                _phantom_share(_breadth(rets.iloc[p + 1 - RAW_WINDOW:p + 1]), b_tested)
                for p in past_pos
            ]
            all_ps = np.array(past_ps + [ps_now], dtype=float)
            phantom = ps_now > float(np.percentile(all_ps, PS_PERCENTILE))

        # Calm regime.
        vol63 = spy.rolling(CALM_VOL_WINDOW).std().dropna()
        calm = bool(len(vol63) > 0 and float(vol63.iloc[-1]) < float(vol63.median()))

        if calm and phantom:
            w = {t: DEFENSIVE_RISKY_SHARE / len(RISKY) for t in RISKY}
            w[DEFENSIVE] = DEFENSIVE_SHY_SHARE
            return w
        return self._base()
