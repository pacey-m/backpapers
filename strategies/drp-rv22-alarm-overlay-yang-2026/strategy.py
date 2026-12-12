"""Distributional and volatility alarm equity exposure overlay (four markets).

Paper: Yang, F. and Qiu, T. (2026), "When Do Distributional Alarms Improve
Downside Risk Control? Evidence from Four Equity Markets", Research Square
preprint. doi:10.21203/rs.3.rs-11661086/v1

Rules (meta.json "rules"):
1. Universe and sleeves: SPY, EWU, EWJ and EWH, each with a base sleeve of 25%
   of NAV. Each sleeve is evaluated independently on its own ETF's prices.
2. Rebalance daily at the close. On each decision date, compute daily log
   returns of the ETF from all available history (up to about 700 sessions).
3. Windows: for every session s with 22 consecutive valid returns ending at s,
   form the window of those 22 log returns, sorted ascending (a 22-element vector).
4. RV22 score for window s: the square root of the mean of the 22 squared returns.
5. DRP prototypes: fit a two-cluster k-medians partition on all available windows
   (sorted vectors), using as distance the mean absolute difference between
   corresponding sorted values (the 1-D Wasserstein-1 distance).
6. Initialisation: split the windows into those with RV22 above the median RV22
   and those at or below it. Each cluster's prototype is the coordinate-wise
   median of its members' sorted vectors.
7. Iteration: repeat up to 20 times, stopping early if assignments stop
   changing. In each pass, assign every window to the nearer prototype, then
   recompute each prototype as the coordinate-wise median of its members. If a
   cluster becomes empty, keep its previous prototype.
8. Labelling: the prototype with the higher root-mean-square value is the
   high-stress prototype H; the other is the low-stress prototype L.
9. DRP score for window s: (dL - dH) / (dL + dH), where dL and dH are the W1
   distances from the window to L and H. The score is 0 if both distances are 0.
10. Threshold calibration, separately for RV22 and DRP over all windows in the
    available history: for each q in (0.90, 0.925, 0.95, 0.975, 0.99), the
    threshold is the q-quantile of the score series.
11. For each candidate threshold, a window is alarmed if the score exceeded the
    threshold on it and on the 4 preceding windows (5 consecutive exceedances).
    Choose the lowest q whose alarmed share of windows is at most 5%; if none
    qualifies, use q = 0.99.
12. Alarm today: the signal is in alarm if its score exceeded its calibrated
    threshold on each of the last 5 sessions, including today.
13. Sleeve exposure: RV22 alarm on -> 0.125; only DRP alarm on -> 0.1875;
    neither -> 0.25.
14. Warm-up and missing data: fewer than 252 complete windows -> 0.25. If
    today's score cannot be computed because of a missing price, keep that
    sleeve's previous weight.
15. Removed capital stays in cash. Long-only, gross exposure at most 1.

Implementation notes
* Returns are log(p_t / p_{t-1}) on consecutive rows with no forward-filling;
  a missing or non-positive price makes the adjacent returns invalid, and a
  window needs 22 valid returns in a row.
* "Consecutive" windows means windows ending on consecutive sessions (rows);
  a session without a valid window breaks a streak of exceedances.
* "Exceeded" is strict (score > threshold). Quantiles use numpy's default
  linear interpolation. The alarmed share divides by the number of valid windows.
* In k-medians, a window equally distant from both prototypes goes to the
  cluster initialised as low-RV. A pass whose assignments equal the previous
  ones stops the loop. If the initial split leaves a cluster empty (all RV22
  equal), its prototype is the median of all windows.
* If both prototypes have the same RMS, the one initialised from the high-RV
  group is H.
* The warm-up check (fewer than 252 windows) is applied before the
  missing-today check; a missing today returns None for that ticker (keep).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "EWU", "EWJ", "EWH"]
BASE = 0.25
RV_ALARM_WEIGHT = 0.125
DRP_ONLY_WEIGHT = 0.1875
WINDOW = 22
MIN_WINDOWS = 252
STREAK = 5
MAX_ITER = 20
QUANTILES = (0.90, 0.925, 0.95, 0.975, 0.99)
MAX_ALARM_SHARE = 0.05


def _w1(x: np.ndarray, proto: np.ndarray) -> np.ndarray:
    return np.mean(np.abs(x - proto), axis=1)


def _drp_scores(x: np.ndarray, rv: np.ndarray) -> np.ndarray:
    high = rv > np.median(rv)
    overall = np.median(x, axis=0)
    protos = [
        np.median(x[~high], axis=0) if (~high).any() else overall,
        np.median(x[high], axis=0) if high.any() else overall,
    ]
    assign = high.astype(int)
    for _ in range(MAX_ITER):
        d = np.column_stack([_w1(x, protos[0]), _w1(x, protos[1])])
        new_assign = np.where(d[:, 1] < d[:, 0], 1, 0)
        if np.array_equal(new_assign, assign):
            break
        assign = new_assign
        for k in (0, 1):
            members = assign == k
            if members.any():
                protos[k] = np.median(x[members], axis=0)
    rms = [float(np.sqrt(np.mean(p ** 2))) for p in protos]
    h_idx = 0 if rms[0] > rms[1] else 1
    d_h = _w1(x, protos[h_idx])
    d_l = _w1(x, protos[1 - h_idx])
    total = d_l + d_h
    safe = np.where(total > 0.0, total, 1.0)
    return np.where(total > 0.0, (d_l - d_h) / safe, 0.0)


def _alarm_today(score_full: np.ndarray, ok: np.ndarray) -> bool:
    vals = score_full[ok]
    n_win = len(vals)
    filled = np.where(ok, score_full, -np.inf)
    last_alarm = False
    for q in QUANTILES:
        thr = float(np.quantile(vals, q))
        exceed = ok & (filled > thr)
        alarmed = np.lib.stride_tricks.sliding_window_view(exceed, STREAK).all(axis=1)
        last_alarm = bool(alarmed[-1])
        if alarmed.sum() / n_win <= MAX_ALARM_SHARE:
            return last_alarm
    return last_alarm  # q = 0.99 (last candidate) when none qualifies


def _sleeve_weight(col: pd.Series) -> float | None:
    p = col.to_numpy(dtype=float)
    p = np.where(np.isfinite(p) & (p > 0.0), p, np.nan)
    if len(p) < WINDOW + 1:
        return BASE
    r = np.full(len(p), np.nan)
    r[1:] = np.log(p[1:] / p[:-1])
    sw = np.lib.stride_tricks.sliding_window_view(r, WINDOW)
    ok = np.isfinite(sw).all(axis=1)
    if int(ok.sum()) < MIN_WINDOWS:
        return BASE
    if not ok[-1]:
        return None
    x = np.sort(sw[ok], axis=1)
    rv = np.sqrt(np.mean(x ** 2, axis=1))
    drp = _drp_scores(x, rv)

    rv_full = np.full(len(ok), np.nan)
    rv_full[ok] = rv
    drp_full = np.full(len(ok), np.nan)
    drp_full[ok] = drp

    if _alarm_today(rv_full, ok):
        return RV_ALARM_WEIGHT
    if _alarm_today(drp_full, ok):
        return DRP_ONLY_WEIGHT
    return BASE


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        out: dict[str, float | None] = {}
        for t in self.universe:
            w = _sleeve_weight(prices[t])
            out[t] = None if w is None else float(w)
        return out
