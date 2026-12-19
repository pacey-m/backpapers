"""Cointegration pairs trading on large crypto coins.

Paper: Fang, F., Ventre, C., Basios, M., Kanthan, L., Martinez-Rego, D., Wu, F.
and Li, L. (2022), "Cryptocurrency trading: a comprehensive survey",
Financial Innovation 8, 13. doi:10.1186/s40854-021-00321-6

Rules (meta.json "rules"):
1. Universe: the 10 listed coins. Use daily closes (UTC) of log prices.
2. Pair selection: every 30 days (and on the first decision date), use the
   trailing 250 days of log prices. For every pair (A,B), regress logA on logB
   with OLS (intercept plus hedge ratio beta). Compute the residual spread and
   run an Augmented Dickey-Fuller style test on it: regress the spread's daily
   change on its lagged level (no lags, with constant) and take the t-statistic
   of the lagged level coefficient. Keep pairs with t-stat below -3.0. Rank by
   t-stat (most negative first) and keep at most the 4 best pairs, no coin used
   in more than one pair. Freeze each pair's beta, spread mean and spread std
   from this window until the next selection.
3. Signal: each day compute z = (spread - mean)/std for each selected pair,
   with spread = logA - beta*logB using the current closes.
4. Entry: if z > 2, short A and long B. If z < -2, long A and short B. Entry
   only if the pair is flat.
5. Exit: close the pair when |z| < 0.5, or if |z| > 4 (stop-loss), or after 30
   days in the trade. A pair dropped at reselection is closed unless it is
   selected again.
6. Sizing: each active pair gets gross exposure of 0.4 of NAV: weight on A =
   +/-0.4/(1+|beta|) and on B = -/+0.4*|beta|/(1+|beta|); pairs with
   beta <= 0 are discarded. Maximum gross 1.6 with 4 pairs. Rest is cash.
7. On days with no signal change, return no change.

Implementation notes
* The engine keeps no state, so the 30-day selection schedule is a fixed
  calendar grid: selection dates are the days whose day count since
  1970-01-01 is a multiple of 30. On every decision date the selection is
  recomputed from the 250 daily log closes ending at the latest grid date
  (deterministic, so identical to freezing it). The first decision date uses
  the latest grid date at or before it rather than its own window.
* Pairs are unordered; A is the coin listed first in the universe, B the
  other (logA regressed on logB). Beta <= 0 pairs are discarded before ranking.
  Ties in t-stat are broken by universe order.
* Spread mean = OLS intercept (mean of logA - beta*logB over the window);
  spread std = sample std (ddof=1) of the residuals.
* An active pair is recognised from ctx.holdings: both legs held with opposite
  signs. Any held coin that is not a leg of an active selected pair (dropped at
  reselection, or a lone leg) is closed; a pair is entered only when both legs
  are flat, so after such a close the pair can enter the next day at earliest.
* Entry fires on z > 2 / z < -2 exactly as written, even if |z| > 4.
* Time stop: exit when the longer-held leg has been held >= 30 days. All exits
  are checked on daily closes only (close-based stop).
* lookback = 280 days: up to 29 days back to the latest grid date plus 250
  days of window.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
RESELECT_DAYS = 30
TSTAT_MAX = -3.0
MAX_PAIRS = 4
ENTRY_Z = 2.0
EXIT_Z = 0.5
STOP_Z = 4.0
MAX_HOLD = 30
PAIR_GROSS = 0.4
EPOCH = pd.Timestamp("1970-01-01")


def _fit(y: np.ndarray, x: np.ndarray) -> tuple[float, float, float, float] | None:
    """OLS y = a + b x, ADF t-stat of residuals; returns (beta, mean, std, tstat)."""
    xm, ym = x.mean(), y.mean()
    sxx = float(((x - xm) ** 2).sum())
    if sxx <= 0.0:
        return None
    beta = float(((x - xm) * (y - ym)).sum()) / sxx
    alpha = float(ym - beta * xm)
    resid = y - alpha - beta * x
    std = float(resid.std(ddof=1))
    if not std > 0.0:
        return None
    lag = resid[:-1]
    d = np.diff(resid)
    lm = lag.mean()
    slag = float(((lag - lm) ** 2).sum())
    if slag <= 0.0:
        return None
    g = float(((lag - lm) * (d - d.mean())).sum()) / slag
    c = float(d.mean() - g * lm)
    e = d - c - g * lag
    n = len(d)
    s2 = float((e ** 2).sum()) / (n - 2)
    if not s2 > 0.0:
        return None
    tstat = g / math.sqrt(s2 / slag)
    return beta, alpha, std, tstat


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD",
        "XLM-USD", "ETC-USD", "DASH-USD", "XMR-USD", "ZEC-USD",
    ]
    rebalance = "D"
    lookback = 280

    def _select(self, prices: pd.DataFrame, date: pd.Timestamp) -> list[tuple[str, str, float, float, float]]:
        days = (date.normalize() - EPOCH).days
        sel_date = date - pd.Timedelta(days=days % RESELECT_DAYS)
        window = prices.loc[prices.index <= sel_date].iloc[-WINDOW:]
        if len(window) < WINDOW:
            return []
        logp = np.log(window)
        cands = []
        tick = self.universe
        for i in range(len(tick)):
            for j in range(i + 1, len(tick)):
                a, b = tick[i], tick[j]
                y = logp[a].to_numpy(dtype=float)
                x = logp[b].to_numpy(dtype=float)
                if not (np.isfinite(y).all() and np.isfinite(x).all()):
                    continue
                fit = _fit(y, x)
                if fit is None:
                    continue
                beta, mean, std, tstat = fit
                if beta <= 0.0 or not math.isfinite(tstat) or tstat >= TSTAT_MAX:
                    continue
                cands.append((tstat, i, j, a, b, beta, mean, std))
        cands.sort(key=lambda c: (c[0], c[1], c[2]))
        used: set[str] = set()
        pairs = []
        for _, _, _, a, b, beta, mean, std in cands:
            if a in used or b in used:
                continue
            used.update((a, b))
            pairs.append((a, b, beta, mean, std))
            if len(pairs) == MAX_PAIRS:
                break
        return pairs

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        pairs = self._select(prices, ctx.date)
        last = prices.iloc[-1]
        held = {t: w for t, w in ctx.holdings.items() if w != 0.0}
        out: dict[str, float] = {}
        in_active: set[str] = set()

        for a, b, beta, mean, std in pairs:
            pa, pb = float(last[a]), float(last[b])
            if not (pa > 0.0 and pb > 0.0 and math.isfinite(pa) and math.isfinite(pb)):
                continue
            z = (math.log(pa) - beta * math.log(pb) - mean) / std
            if not math.isfinite(z):
                continue
            ha, hb = held.get(a, 0.0), held.get(b, 0.0)
            if ha != 0.0 and hb != 0.0 and (ha > 0.0) != (hb > 0.0):
                in_active.update((a, b))
                days_held = max(ctx.sessions_held(a, prices), ctx.sessions_held(b, prices))
                if abs(z) < EXIT_Z or abs(z) > STOP_Z or days_held >= MAX_HOLD:
                    out[a] = 0.0
                    out[b] = 0.0
            elif ha == 0.0 and hb == 0.0:
                if z > ENTRY_Z:
                    side = -1.0
                elif z < -ENTRY_Z:
                    side = 1.0
                else:
                    continue
                out[a] = float(side * PAIR_GROSS / (1.0 + beta))
                out[b] = float(-side * PAIR_GROSS * beta / (1.0 + beta))

        for t in held:
            if t not in in_active and t not in out:
                out[t] = 0.0

        return out if out else None
