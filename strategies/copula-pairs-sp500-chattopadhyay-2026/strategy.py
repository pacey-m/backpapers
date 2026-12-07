"""Copula-implied pseudo-cointegration pairs trading on S&P 500 members.

Paper: Chattopadhyay, S. (2026), "Beyond Linear Cointegration: A Copula-Implied
Pseudo Cointegration Framework for Non-linear Pair Selection and Statistical
Arbitrage", SSRN Working Paper 7700618. doi:10.2139/ssrn.7700618

Rules (meta.json "rules"):
1. Formation (on the last session of each month): take the S&P 500 members on
   that date that have 253 consecutive valid adjusted closes ending that day.
   Compute 252 daily log returns for each of these stocks.
2. Compute the Spearman rank-correlation matrix of these returns across all
   eligible stocks. Keep the 200 distinct pairs with the highest Spearman
   correlation as candidates.
3. For each candidate pair (A, B), build pseudo-observations u_t = rank(r_t)/253
   for each stock over the 252 formation days. Set z_t = Phi^{-1}(u_t). The
   Gaussian-copula parameter rho is the Pearson correlation of z_A and z_B.
   Skip pairs with |rho| >= 0.999.
4. Copula-implied residual: m_t = h(u_A|u_B) - 0.5 with
   h(u_A|u_B) = Phi((z_A - rho*z_B) / sqrt(1 - rho^2)). The pseudo-spread is
   CMI_t = cumulative sum of m_t over the formation window.
5. Stationarity test: ADF regression without lags and with a constant,
   delta CMI_t = a + b*CMI_{t-1} + e_t. Keep pairs whose t-statistic on b is
   below -2.86.
6. Among the kept pairs, select up to 20 with the most negative t-statistics,
   with no stock in more than 2 selected pairs (skip a pair that would break
   the cap). These pairs trade during the following calendar month.
7. Trading period: CMI = 0 at formation. On each session of the next month,
   compute each stock's daily log return r, map it to
   u = (number of formation returns <= r) / 253 clipped to [1/253, 252/253],
   and add m = Phi((z_A - rho*z_B) / sqrt(1 - rho^2)) - 0.5 to CMI.
8. Entry: if flat and CMI > +0.5, short A and long B; if CMI < -0.5, long A
   and short B. A pair enters at most once per side per trading period, but
   may re-enter after an exit if the threshold is crossed again.
9. Exit: close when CMI crosses zero (sign change relative to the entry sign,
   or equals 0). Close all open pairs on the last session of the month. Close
   a pair immediately if either stock leaves the index or has no price.
10. Weights: each of the 20 pair slots gets +0.05 on the long leg and -0.05 on
    the short leg. Unused or flat slots stay in cash.
11. Evaluated daily; on days with no entry, exit or month-end change the target
    weights are unchanged.

Implementation notes
* No state is kept between calls. On each decision date the strategy finds the
  last month-end in the window before t, redoes that formation and replays CMI,
  entries and exits over the sessions since then (deterministic). The forced
  first decision (mid-month) therefore trades the pairs formed at the previous
  month-end, as if they had been traded since then.
* On a month-end decision every pair is closed (return {}); the new pairs start
  flat with CMI = 0 and trade from the next session.
* The engine only passes today's index members, so the replayed formation uses
  the stocks that are members today (with 253 valid closes ending at the
  formation date). A stock that left the index since formation cannot be held
  (its pair is effectively dropped and the selection may fill the slot with the
  next pair); a stock that joined after formation can enter the selection.
* "At most once per side" is read literally: after a short-A trade has exited,
  the pair may still enter the long-A side (and vice versa), but not the same
  side again in the same trading period. Exits are checked before entries on
  each session, so a pair can exit and enter the opposite side the same day.
* Spearman = Pearson correlation of column-wise average ranks; ties among
  candidate pairs are broken by ticker order. Phi uses math.erf; Phi^{-1} uses
  Acklam's rational approximation.
* A stock appearing in two open pairs gets the net of its legs. Only tickers
  whose net target changed are traded; others are kept (None) and drift. If
  the drifted kept positions plus new trades would exceed gross 2.0, all
  targets are re-sent at exactly +/-0.05 per leg.
* Signals use daily closes only; a missing or non-positive price on a session
  closes the pair for the rest of the trading period.
* lookback = 300 sessions: 253 formation closes plus up to ~23 trading sessions.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_RETURNS = 252
N_OBS = 253.0
N_CANDIDATES = 200
MAX_RHO = 0.999
ADF_CRIT = -2.86
MAX_PAIRS = 20
MAX_PAIRS_PER_STOCK = 2
ENTRY = 0.5
LEG = 0.05
MAX_GROSS = 2.0
SQRT2 = math.sqrt(2.0)

_A = (-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
      1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00)
_B = (-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
      6.680131188771011e+01, -1.328068155288572e+01)
_C = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
      -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00)
_D = (7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
      3.754408661907416e+00)
_P_LOW = 0.02425


def _ppf(p: np.ndarray) -> np.ndarray:
    """Acklam's approximation of the standard normal inverse CDF (0 < p < 1)."""
    p = np.clip(np.asarray(p, dtype=float), 1e-12, 1.0 - 1e-12)
    q = p - 0.5
    r = q * q
    central = ((((((_A[0] * r + _A[1]) * r + _A[2]) * r + _A[3]) * r + _A[4]) * r + _A[5]) * q
               / (((((_B[0] * r + _B[1]) * r + _B[2]) * r + _B[3]) * r + _B[4]) * r + 1.0))
    ql = np.sqrt(-2.0 * np.log(p))
    lower = ((((((_C[0] * ql + _C[1]) * ql + _C[2]) * ql + _C[3]) * ql + _C[4]) * ql + _C[5])
             / ((((_D[0] * ql + _D[1]) * ql + _D[2]) * ql + _D[3]) * ql + 1.0))
    qu = np.sqrt(-2.0 * np.log(1.0 - p))
    upper = -((((((_C[0] * qu + _C[1]) * qu + _C[2]) * qu + _C[3]) * qu + _C[4]) * qu + _C[5])
              / ((((_D[0] * qu + _D[1]) * qu + _D[2]) * qu + _D[3]) * qu + 1.0))
    return np.where(p < _P_LOW, lower, np.where(p > 1.0 - _P_LOW, upper, central))


def _cdf(x: np.ndarray) -> np.ndarray:
    erf = np.vectorize(math.erf, otypes=[float])
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=float) / SQRT2))


def _adf_t(cmi: np.ndarray) -> float:
    """t-statistic on b in delta CMI_t = a + b*CMI_{t-1} + e_t (no lags)."""
    dy = np.diff(cmi)
    x = cmi[:-1]
    n = len(dy)
    xm = x - x.mean()
    sxx = float((xm ** 2).sum())
    if n <= 2 or sxx <= 0.0:
        return math.nan
    b = float((xm * (dy - dy.mean())).sum()) / sxx
    a = float(dy.mean()) - b * float(x.mean())
    resid = dy - a - b * x
    s2 = float((resid ** 2).sum()) / (n - 2)
    se = math.sqrt(s2 / sxx) if s2 > 0.0 else 0.0
    return b / se if se > 0.0 else math.nan


def _formation(window: pd.DataFrame) -> list[tuple[str, str, float, np.ndarray, np.ndarray]]:
    """Select pairs from a 253-row window ending at the formation date."""
    valid = window.notna().all() & (window > 0).all()
    cols = sorted(str(c) for c in window.columns if bool(valid[c]))
    if len(cols) < 2:
        return []
    px = window[cols].to_numpy(dtype=float)
    rets = np.diff(np.log(px), axis=0)
    ranks = pd.DataFrame(rets).rank(method="average").to_numpy(dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = np.corrcoef(ranks, rowvar=False)
    iu, ju = np.triu_indices(len(cols), 1)
    vals = corr[iu, ju]
    vals = np.where(np.isfinite(vals), vals, -np.inf)
    order = np.lexsort((ju, iu, -vals))[:N_CANDIDATES]
    z_all = _ppf(ranks / N_OBS)

    kept = []
    for pos, k in enumerate(order):
        if not np.isfinite(vals[k]):
            continue
        i, j = int(iu[k]), int(ju[k])
        za, zb = z_all[:, i], z_all[:, j]
        with np.errstate(invalid="ignore", divide="ignore"):
            rho = float(np.corrcoef(za, zb)[0, 1])
        if not math.isfinite(rho) or abs(rho) >= MAX_RHO:
            continue
        m = _cdf((za - rho * zb) / math.sqrt(1.0 - rho * rho)) - 0.5
        tstat = _adf_t(np.cumsum(m))
        if math.isfinite(tstat) and tstat < ADF_CRIT:
            kept.append((tstat, pos, i, j, rho))
    kept.sort(key=lambda x: (x[0], x[1]))

    count: dict[int, int] = {}
    selected = []
    for _, _, i, j, rho in kept:
        if len(selected) >= MAX_PAIRS:
            break
        if count.get(i, 0) >= MAX_PAIRS_PER_STOCK or count.get(j, 0) >= MAX_PAIRS_PER_STOCK:
            continue
        count[i] = count.get(i, 0) + 1
        count[j] = count.get(j, 0) + 1
        selected.append((cols[i], cols[j], rho, np.sort(rets[:, i]), np.sort(rets[:, j])))
    return selected


def _z_from_return(r: float, sorted_rets: np.ndarray) -> float:
    u = float(np.searchsorted(sorted_rets, r, side="right")) / N_OBS
    u = min(max(u, 1.0 / N_OBS), (N_OBS - 1.0) / N_OBS)
    return float(_ppf(np.array([u]))[0])


def _net(pairs: list, positions: list[int]) -> dict[str, float]:
    """Net weights: position +1 = short A / long B, -1 = long A / short B."""
    net: dict[str, float] = {}
    for (a, b, _, _, _), p in zip(pairs, positions):
        if p != 0:
            net[a] = net.get(a, 0.0) - LEG * p
            net[b] = net.get(b, 0.0) + LEG * p
    return {t: float(w) for t, w in net.items() if abs(w) > 1e-12}


def _replay(prices: pd.DataFrame, f_pos: int, pairs: list) -> tuple[dict[str, float], dict[str, float]]:
    """Replay CMI and positions from formation to t; return (today, previous session)."""
    n = len(prices)
    cmi = [0.0] * len(pairs)
    pos = [0] * len(pairs)
    used: list[set[int]] = [set() for _ in pairs]
    dead = [False] * len(pairs)
    series = {t: prices[t].to_numpy(dtype=float) for p in pairs for t in (p[0], p[1])}
    prev: dict[str, float] = {}
    for k in range(f_pos + 1, n):
        prev = _net(pairs, pos)
        for q, (a, b, rho, sa, sb) in enumerate(pairs):
            if dead[q]:
                continue
            pa0, pa1 = series[a][k - 1], series[a][k]
            pb0, pb1 = series[b][k - 1], series[b][k]
            if not all(math.isfinite(v) and v > 0.0 for v in (pa0, pa1, pb0, pb1)):
                dead[q] = True
                pos[q] = 0
                continue
            za = _z_from_return(math.log(pa1 / pa0), sa)
            zb = _z_from_return(math.log(pb1 / pb0), sb)
            h = 0.5 * (1.0 + math.erf((za - rho * zb) / math.sqrt(1.0 - rho * rho) / SQRT2))
            cmi[q] += h - 0.5
            if pos[q] != 0 and cmi[q] * pos[q] <= 0.0:
                pos[q] = 0
            if pos[q] == 0:
                if cmi[q] > ENTRY and 1 not in used[q]:
                    pos[q] = 1
                    used[q].add(1)
                elif cmi[q] < -ENTRY and -1 not in used[q]:
                    pos[q] = -1
                    used[q].add(-1)
    return _net(pairs, pos), prev


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if ctx.is_month_end:
            return {} if ctx.holdings else None

        ym = np.asarray(prices.index.year * 12 + prices.index.month)
        ends = np.flatnonzero(np.diff(ym) != 0)
        if len(ends) == 0 or ends[-1] < FORMATION_RETURNS:
            return {} if ctx.holdings else None
        f_pos = int(ends[-1])

        window = prices.iloc[f_pos - FORMATION_RETURNS:f_pos + 1]
        pairs = _formation(window)
        desired, prev = _replay(prices, f_pos, pairs)

        out: dict[str, float | None] = {}
        changed = any(t not in desired for t in ctx.holdings)
        for t, w in desired.items():
            held = ctx.holdings.get(t, 0.0)
            if held * w > 0.0 and abs(prev.get(t, 0.0) - w) < 1e-12:
                out[t] = None
            else:
                out[t] = w
                changed = True
        if not changed:
            return None

        gross = sum(abs(ctx.holdings.get(t, 0.0)) if v is None else abs(v) for t, v in out.items())
        if gross > MAX_GROSS:
            return dict(desired)
        return out
