"""Heterogeneous linear/nonlinear ensemble cross-sectional stock ranking (S&P 500).

Paper: Li, D. (2026), "Diversification Across Predictors: Heterogeneous Ensemble
Learning for Cross-Sectional Return Prediction", Proceedings of the 7th ACM
International Conference on AI in Finance (ICAIF '26). doi:10.1145/3858063.3858743

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (last session of each week).
   Use only the adjusted close history provided (up to about 500 sessions).
2. Features per stock and date t: close returns over 1, 2, 5, 10, 20 and 60
   sessions; 20-session and 60-session standard deviation of daily returns; close
   divided by its 5-, 10-, 20- and 60-session simple moving average minus 1; close
   divided by the 20-session maximum and by the 20-session minimum, each minus 1.
   This gives 14 features. Transform each feature to its cross-sectional rank
   scaled to [-0.5, 0.5] on each date.
3. Target: the cross-sectional rank (scaled to [-0.5, 0.5]) of the stock's
   5-session forward return.
4. Training set at each decision date T: use dates t = T-5-k*5, spaced 5 sessions
   apart, going back about 400 sessions. Each target uses data up to t+5 <= T
   (no lookahead). Include only stocks that are members on date T and have
   complete features and target.
5. Ensemble of N=20 predictors with a fixed random seed (deterministic). Types
   cycle round-robin: OLS, ridge (alpha 1e-3 times n_samples), lasso (L1 via
   ISTA, alpha 1e-3), elastic net (L1+L2), a one-hidden-layer MLP (width 16, tanh,
   full-batch gradient descent for 200 steps with weight decay 1e-4), and a second
   MLP type with width 8. Each predictor trains on a bootstrap sample of 88% of
   the training rows drawn with replacement and a random 50% subset of the 14
   features, resampled for each predictor, ensuring every feature is used by at
   least one predictor.
6. IC filter: hold out the most recent 20% of training dates as validation.
   Compute each predictor's mean daily cross-sectional rank IC on validation.
   Drop predictors whose mean IC is below (mean IC across predictors - 1.5 * std
   of IC across predictors).
7. Score today's cross-section as the equal-weight average of the surviving
   predictors' outputs.
8. Portfolio: long the 50 highest-scored stocks at +0.01 each and short the 50
   lowest-scored at -0.01 each. Gross 1.0, net 0. Hold until the next weekly
   rebalance, then recompute everything.

Implementation notes
* The validator forbids np.random, so the "fixed random seed" is a hand-written
  counter-based generator (SplitMix64 mixing in numpy uint64) seeded with the
  constant SEED, re-created identically at every decision: same input, same output.
* Training dates: t = T-5-5k for k = 0..79 (t >= T-400). Predictors are fitted on
  the older 80% of these dates and validated on the most recent 20%; the same
  fitted predictors score today's cross-section (no refit on all dates).
* Ranks are taken on each date among the stocks with complete features (and, for
  training dates, a finite target); ties get the average rank. Dates with fewer
  than 10 such stocks are skipped.
* Feature subsets: 7 of 14 features drawn independently per predictor; if some
  feature is unused by all 20 predictors, all subsets are redrawn (a fallback of
  complementary pairs guarantees coverage).
* Linear models are fitted on centred data with an unpenalised intercept. Lasso
  and elastic net minimise (1/2n)||y - Xw||^2 + penalty by 100 ISTA steps; the
  elastic net uses alpha 1e-3 with an L1 ratio of 0.5 (the rules do not give one).
* MLPs: MSE loss, learning rate 0.05, Glorot-uniform initial weights.
* The MLPs train on the distinct rows of the bootstrap sample weighted by how often
  each was drawn, in single precision: the same loss, about 3.5 times faster.
* A predictor with constant validation predictions has a rank IC of 0 on that
  date. The std of IC across predictors is the population std (ddof 0).
* No trade (return None) if fewer than 20 training dates or 2000 training rows
  exist, or if fewer than 100 stocks can be scored today. Score ties are broken
  by ticker.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SEED = 20261216
N_PRED = 20
N_FEAT = 14
N_SUB = 7
HORIZON = 5
STEP = 5
N_DATES = 80                 # t = T-5-5k, k = 0..79, back to T-400
VAL_FRAC = 0.20
BOOT_FRAC = 0.88
RIDGE_ALPHA = 1e-3           # times n_samples
LASSO_ALPHA = 1e-3
ENET_ALPHA = 1e-3
ENET_L1_RATIO = 0.5
ISTA_ITERS = 100
MLP_STEPS = 200
MLP_LR = 0.05
MLP_WD = 1e-4
TYPES = ["ols", "ridge", "lasso", "enet", "mlp16", "mlp8"]
IC_K = 1.5
N_SIDE = 50
LEG_WEIGHT = 0.01
MIN_DATES = 20
MIN_ROWS = 2000
MIN_DATE_ROWS = 10
MIN_SCORED = 100

_GOLD = np.uint64(0x9E3779B97F4A7C15)
_M1 = np.uint64(0xBF58476D1CE4E5B9)
_M2 = np.uint64(0x94D049BB133111EB)
_TWO32 = np.uint64(4294967296)


def _mix(z: np.ndarray) -> np.ndarray:
    z = z + _GOLD
    z = (z ^ (z >> np.uint64(30))) * _M1
    z = (z ^ (z >> np.uint64(27))) * _M2
    return z ^ (z >> np.uint64(31))


def _uniform(stream: int, n: int) -> np.ndarray:
    """n deterministic uniforms in [0, 1) for a given stream id."""
    x = np.uint64(stream) * _TWO32 + np.arange(n, dtype=np.uint64)
    z = _mix(_mix(x ^ np.uint64(SEED)))
    return (z >> np.uint64(11)).astype(np.float64) * (1.0 / 9007199254740992.0)


def _feature_subsets() -> list[np.ndarray]:
    for attempt in range(100):
        subs = [np.sort(np.argsort(_uniform(1000 + attempt * N_PRED + i, N_FEAT), kind="stable")[:N_SUB])
                for i in range(N_PRED)]
        if len(set(np.concatenate(subs).tolist())) == N_FEAT:
            return subs
    subs = []
    for i in range(N_PRED):
        if i % 2 == 0:
            subs.append(np.sort(np.argsort(_uniform(5000 + i, N_FEAT), kind="stable")[:N_SUB]))
        else:
            subs.append(np.setdiff1d(np.arange(N_FEAT), subs[-1]))
    return subs


def _features(p: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    r1 = p / p.shift(1) - 1.0
    frames = [p / p.shift(h) - 1.0 for h in (1, 2, 5, 10, 20, 60)]
    frames += [r1.rolling(20).std(), r1.rolling(60).std()]
    frames += [p / p.rolling(w).mean() - 1.0 for w in (5, 10, 20, 60)]
    frames += [p / p.rolling(20).max() - 1.0, p / p.rolling(20).min() - 1.0]
    feats = np.stack([f.to_numpy(dtype=float) for f in frames])
    feats = np.where(np.isfinite(feats), feats, np.nan)
    fwd = (p.shift(-HORIZON) / p - 1.0).to_numpy(dtype=float)
    fwd = np.where(np.isfinite(fwd), fwd, np.nan)
    return feats, fwd


def _rank_scaled(a: np.ndarray) -> np.ndarray:
    m = a.shape[0]
    if m < 2:
        return np.zeros_like(a, dtype=float)
    r = pd.DataFrame(a).rank(axis=0, method="average").to_numpy(dtype=float)
    return (r - 1.0) / (m - 1.0) - 0.5


def _fit_linear(x: np.ndarray, y: np.ndarray, kind: str) -> tuple[np.ndarray, float]:
    n, d = x.shape
    xm, ym = x.mean(axis=0), float(y.mean())
    xc, yc = x - xm, y - ym
    if kind == "ols":
        w = np.linalg.lstsq(xc, yc, rcond=None)[0]
    elif kind == "ridge":
        w = np.linalg.solve(xc.T @ xc + RIDGE_ALPHA * n * np.eye(d), xc.T @ yc)
    else:
        if kind == "lasso":
            l1, l2 = LASSO_ALPHA, 0.0
        else:
            l1, l2 = ENET_ALPHA * ENET_L1_RATIO, ENET_ALPHA * (1.0 - ENET_L1_RATIO)
        gram = xc.T @ xc / n
        xty = xc.T @ yc / n
        lip = float(np.linalg.eigvalsh(gram).max()) + l2
        w = np.zeros(d)
        if lip > 0.0:
            step = 1.0 / lip
            for _ in range(ISTA_ITERS):
                z = w - step * (gram @ w - xty + l2 * w)
                w = np.sign(z) * np.maximum(np.abs(z) - step * l1, 0.0)
    return w, ym - float(xm @ w)


def _fit_mlp(x: np.ndarray, y: np.ndarray, counts: np.ndarray, width: int, stream: int) -> tuple:
    """Fit on rows (x, y), each counting ``counts`` times."""
    d = x.shape[1]
    f32 = np.float32
    u = _uniform(stream, d * width + width)
    w1 = ((u[: d * width] * 2.0 - 1.0).reshape(d, width) * math.sqrt(6.0 / (d + width))).astype(f32)
    w2 = ((u[d * width:] * 2.0 - 1.0) * math.sqrt(6.0 / (width + 1))).astype(f32)
    b1 = np.zeros(width, dtype=f32)
    share = counts / counts.sum()
    b2 = float((y * share).sum())
    x, y, share = x.astype(f32), y.astype(f32), share.astype(f32)
    lr, wd = f32(MLP_LR), f32(MLP_WD)
    for _ in range(MLP_STEPS):
        h = np.tanh(x @ w1 + b1)
        g = (h @ w2 + f32(b2) - y) * share
        gw2 = h.T @ g + wd * w2
        gb2 = float(g.sum())
        gh = (f32(1.0) - h * h) * w2 * g[:, None]
        gw1 = x.T @ gh + wd * w1
        w1 = w1 - lr * gw1
        b1 = b1 - lr * gh.sum(axis=0)
        w2 = w2 - lr * gw2
        b2 -= MLP_LR * gb2
    return w1, b1, w2, b2


def _predict(model: tuple, x: np.ndarray) -> np.ndarray:
    if len(model) == 2:
        return x @ model[0] + model[1]
    w1, b1, w2, b2 = model
    return np.tanh(x @ w1 + b1) @ w2 + b2


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        p = prices.astype(float)
        p = p.where(p > 0)
        feats, fwd = _features(p)
        last = len(p) - 1
        tickers = np.array([str(c) for c in p.columns])

        # Today's cross-section.
        f_today = feats[:, last, :].T
        ok_today = np.isfinite(f_today).all(axis=1)
        if int(ok_today.sum()) < MIN_SCORED:
            return None
        x_today = _rank_scaled(f_today[ok_today])
        tick_today = tickers[ok_today]

        # Training panel.
        dates = [last - HORIZON - k * STEP for k in range(N_DATES)]
        dates = sorted(t for t in dates if t >= 0)
        xs, ys, ds = [], [], []
        for t in dates:
            f = feats[:, t, :].T
            ok = np.isfinite(f).all(axis=1) & np.isfinite(fwd[t])
            if int(ok.sum()) < MIN_DATE_ROWS:
                continue
            xs.append(_rank_scaled(f[ok]))
            ys.append(_rank_scaled(fwd[t][ok].reshape(-1, 1))[:, 0])
            ds.append(np.full(int(ok.sum()), len(ds)))
        n_dates = len(ds)
        if n_dates < MIN_DATES:
            return None
        x_all, y_all, d_all = np.vstack(xs), np.concatenate(ys), np.concatenate(ds)
        if len(y_all) < MIN_ROWS:
            return None
        n_val = max(1, int(round(VAL_FRAC * n_dates)))
        train = d_all < n_dates - n_val
        x_tr, y_tr = x_all[train], y_all[train]
        x_va, y_va, d_va = x_all[~train], y_all[~train], d_all[~train]
        n_tr = len(y_tr)
        if n_tr < 2:
            return None

        subsets = _feature_subsets()
        n_boot = int(BOOT_FRAC * n_tr)
        models, ics = [], []
        for i in range(N_PRED):
            cols = subsets[i]
            idx = np.minimum((_uniform(2000 + i, n_boot) * n_tr).astype(np.int64), n_tr - 1)
            xb, yb = x_tr[idx][:, cols], y_tr[idx]
            kind = TYPES[i % len(TYPES)]
            if kind in ("mlp16", "mlp8"):
                counts = np.bincount(idx, minlength=n_tr)
                drawn = np.nonzero(counts)[0]
                model = _fit_mlp(x_tr[drawn][:, cols], y_tr[drawn], counts[drawn].astype(float),
                                 16 if kind == "mlp16" else 8, 3000 + i)
            else:
                model = _fit_linear(xb, yb, kind)
            pred = _predict(model, x_va[:, cols])
            day_ics = []
            for dv in np.unique(d_va):
                sel = d_va == dv
                pr = pred[sel]
                ic = 0.0
                if len(pr) > 1 and float(np.std(pr)) > 0.0:
                    rp = pd.Series(pr).rank(method="average").to_numpy(dtype=float)
                    c = float(np.corrcoef(rp, y_va[sel])[0, 1])
                    ic = c if math.isfinite(c) else 0.0
                day_ics.append(ic)
            models.append(model)
            ics.append(float(np.mean(day_ics)))

        ic_arr = np.array(ics)
        cutoff = float(ic_arr.mean()) - IC_K * float(ic_arr.std())
        keep = [i for i in range(N_PRED) if ic_arr[i] >= cutoff]
        score = np.mean([_predict(models[i], x_today[:, subsets[i]]) for i in keep], axis=0)
        if not np.isfinite(score).all():
            return None

        longs = np.lexsort((tick_today, -score))[:N_SIDE]
        shorts = np.lexsort((tick_today, score))[:N_SIDE]
        out = {str(tick_today[j]): LEG_WEIGHT for j in longs}
        out.update({str(tick_today[j]): -LEG_WEIGHT for j in shorts})
        return out
