"""Ridge-regression return forecasts in a volatility-capped ETF optimiser.

Paper: Wallberg, O. E. and Karolin, A. (2026), "Simple Portfolios that Deliver
Consistent Decent Returns". arXiv:2610.36491

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using adjusted closes up to and
   including that day (session t). Long-only; weight not invested is cash.
2. An ETF is eligible if it has at least 673 consecutive daily closes ending at
   t. An ineligible ETF gets weight 0.
3. For each eligible ETF and session s: STR(s) = -ln(P[s] / P[s-21]);
   MTM(s) = ln(P[s-21] / P[s-252]); LTR(s) = -ln(P[s-252] / P[s-400]).
4. The target is y(s) = P[s+21] / P[s] - 1.
5. One model per ETF on the 252 sessions s from t-272 to t-21, each sample
   weighted 0.5^((t-21-s)/252).
6. theta = (X'WX + lambda*I)^-1 X'Wy, lambda = 1, no intercept, no
   standardising or demeaning.
7. alpha is theta applied to STR(t), MTM(t), LTR(t).
8. Risk model from the last 504 daily simple returns (zero-mean): volatility by
   exponential weighting (half-life 42). Divide each return by the volatility at
   t, clip to [-4.2, 4.2], take the exponentially weighted second-moment matrix
   (half-life 126) and rescale it to a correlation matrix C.
9. Keep the 10 largest eigen-components of C, set the residual diagonal so the
   total diagonal is 1, scale by the volatilities and 252 to get Sigma.
10. Maximise alpha'w - 0.0005 * sum|w - w_pre|.
11. Subject to 0 <= w <= 0.10; sum(w) <= 1; |w - w_pre| <= 0.05;
    sum|w - w_pre| <= 0.10; sqrt(w' Sigma w) <= 0.08.
12. If a drifted holding is above 0.10, its upper bound is the larger of 0.10
    and w_pre - 0.05.
13. If no weights satisfy all constraints, take the lowest predicted volatility
    weights that satisfy the bounds and trading limits, then scale them all down
    so that predicted volatility is at most 8%.

Implementation notes
* w_pre is the drifted holdings from ctx.holdings.
* The convex problem is solved with a deterministic log-barrier Newton method.
  The trade is split into buys and sells (w = w_pre + buy - sell). A first phase
  minimises variance to find a point inside the risk cap; if none exists, its
  minimum-variance solution is the fallback of rule 13.
* sum(w) <= 1 is also kept in the fallback.
* If forced sales (rule 12) leave no room within the turnover limit, only those
  sales are made, shrunk to the limit, followed by the volatility scaling.
* Weights below 1e-6 are set to 0.
* With fewer than 10 eligible ETFs the portfolio stays in cash.
* Isolated missing closes are forward-filled (never before the first close).
* The engine starts the backtest only once every instrument fills the lookback,
  so the youngest ETF (IAGG) delays the start.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 673
HORIZON = 21
MOM_LOOKBACK = 252
LTR_LOOKBACK = 400
TRAIN = 252
TRAIN_HALF_LIFE = 252.0
RIDGE = 1.0

RISK_WINDOW = 504
VOL_HALF_LIFE = 42.0
CORR_HALF_LIFE = 126.0
CLIP = 4.2
FACTORS = 10
MIN_ELIGIBLE = 10
ANNUAL = 252.0

COST = 0.0005
MAX_WEIGHT = 0.10
MAX_TRADE = 0.05
MAX_TURNOVER = 0.10
VOL_CAP = 0.08
MIN_WEIGHT = 1e-6

GAP_TOL = 1e-8
NEWTON_STEPS = 60


def _forecasts(px: np.ndarray) -> np.ndarray:
    """Ridge forecast of each column's next 21-session return."""
    logp = np.log(px)
    t = len(px) - 1

    def features(s: np.ndarray) -> np.ndarray:
        short = -(logp[s] - logp[s - HORIZON])
        momentum = logp[s - HORIZON] - logp[s - MOM_LOOKBACK]
        reversal = -(logp[s - MOM_LOOKBACK] - logp[s - LTR_LOOKBACK])
        return np.stack([short, momentum, reversal], axis=2)

    s = np.arange(t - HORIZON - TRAIN + 1, t - HORIZON + 1)
    x = features(s)
    y = px[s + HORIZON] / px[s] - 1.0
    decay = 0.5 ** ((t - HORIZON - s) / TRAIN_HALF_LIFE)
    xtx = np.einsum("s,sik,sil->ikl", decay, x, x) + RIDGE * np.eye(3)
    xty = np.einsum("s,sik,si->ik", decay, x, y)
    theta = np.linalg.solve(xtx, xty[:, :, None])[:, :, 0]
    return (theta * features(np.array([t]))[0]).sum(axis=1)


def _covariance(px: np.ndarray) -> np.ndarray:
    """Annualised factor-model covariance of the columns of ``px``."""
    recent = px[-(RISK_WINDOW + 1):]
    returns = recent[1:] / recent[:-1] - 1.0
    age = np.arange(RISK_WINDOW - 1, -1, -1)

    vol_decay = 0.5 ** (age / VOL_HALF_LIFE)
    vol = np.sqrt(vol_decay @ (returns ** 2) / vol_decay.sum())
    vol = np.maximum(vol, 1e-8)

    z = np.clip(returns / vol, -CLIP, CLIP)
    corr_decay = 0.5 ** (age / CORR_HALF_LIFE)
    moment = (z * corr_decay[:, None]).T @ z / corr_decay.sum()
    scale = np.maximum(np.sqrt(np.diag(moment)), 1e-12)
    corr = moment / np.outer(scale, scale)

    values, vectors = np.linalg.eigh(corr)
    k = min(FACTORS, len(values))
    top = vectors[:, -k:]
    common = (top * values[-k:]) @ top.T
    residual = np.clip(1.0 - np.diag(common), 0.0, None)
    model = common + np.diag(residual)
    return ANNUAL * np.outer(vol, vol) * model


def _barrier(
    x: np.ndarray,
    low: np.ndarray,
    high: np.ndarray,
    rows: np.ndarray,
    rhs: np.ndarray,
    base: np.ndarray,
    trade_map: np.ndarray,
    risk_matrix: np.ndarray,
    linear: np.ndarray | None,
) -> np.ndarray:
    """Log-barrier Newton method from a strictly feasible ``x``.

    Risk is variance divided by the squared volatility cap. With ``linear``
    None it minimises risk (stopping early once safely under the cap);
    otherwise it minimises ``linear @ x`` subject to risk < 1.
    """
    risk_hessian = 2.0 * trade_map.T @ risk_matrix @ trade_map
    count = 2 * len(x) + len(rhs) + 1

    def risk_of(v: np.ndarray) -> float:
        w = base + trade_map @ v
        return float(w @ risk_matrix @ w)

    def value(v: np.ndarray, t: float) -> float:
        below = v - low
        above = high - v
        slack = rhs - rows @ v
        if below.min() <= 0.0 or above.min() <= 0.0 or slack.min() <= 0.0:
            return math_inf
        total = -np.log(below).sum() - np.log(above).sum() - np.log(slack).sum()
        risk = risk_of(v)
        if linear is None:
            return float(total + t * risk)
        if risk >= 1.0:
            return math_inf
        return float(total + t * (linear @ v) - np.log(1.0 - risk))

    t = 10.0 if linear is None else 1000.0
    while True:
        for _ in range(NEWTON_STEPS):
            if linear is None and risk_of(x) < 0.99:
                return x
            below = x - low
            above = high - x
            slack = rhs - rows @ x
            w = base + trade_map @ x
            risk_gradient = 2.0 * trade_map.T @ (risk_matrix @ w)
            gradient = -1.0 / below + 1.0 / above + rows.T @ (1.0 / slack)
            hessian = np.diag(1.0 / below ** 2 + 1.0 / above ** 2)
            hessian = hessian + (rows.T / slack ** 2) @ rows
            if linear is None:
                gradient = gradient + t * risk_gradient
                hessian = hessian + t * risk_hessian
            else:
                room = 1.0 - float(w @ risk_matrix @ w)
                gradient = gradient + t * linear + risk_gradient / room
                hessian = (
                    hessian
                    + risk_hessian / room
                    + np.outer(risk_gradient, risk_gradient) / room ** 2
                )
            precond = 1.0 / np.sqrt(np.diag(hessian))
            try:
                step_dir = precond * np.linalg.solve(
                    hessian * np.outer(precond, precond), -precond * gradient
                )
            except np.linalg.LinAlgError:
                break
            decrement = float(-gradient @ step_dir)
            if not decrement > 1e-8:
                break
            step = 1.0
            current = value(x, t)
            while value(x + step * step_dir, t) > current - 0.25 * step * decrement:
                step *= 0.5
                if step < 1e-10:
                    break
            if step < 1e-10:
                break
            x = x + step * step_dir
        if count / t < GAP_TOL:
            return x
        t *= 10.0


def _solve_trades(
    alpha: np.ndarray,
    risk_matrix: np.ndarray,
    pre: np.ndarray,
    lower: np.ndarray,
    upper: np.ndarray,
) -> np.ndarray | None:
    """Optimal (or minimum-variance) weights; None if the limits have no interior."""
    n = len(pre)
    asset = np.concatenate([np.arange(n), np.arange(n)])
    sign = np.concatenate([np.ones(n), -np.ones(n)])
    low = np.concatenate([np.zeros(n), np.maximum(pre - upper, 0.0)])
    high = np.concatenate([np.maximum(upper - pre, 0.0), pre - lower])

    free = high - low > 1e-7
    fixed = ~free
    base = pre + np.bincount(asset[fixed], weights=(sign * low)[fixed], minlength=n)
    turnover_left = MAX_TURNOVER - float(low[fixed].sum())
    budget = 1.0 - float(base.sum())

    asset, sign, low, high = asset[free], sign[free], low[free], high[free]
    m = len(asset)
    if m == 0:
        return None
    buy = sign > 0
    span = high - low
    spare = turnover_left - float(low.sum())
    if spare <= 1e-9:
        return None

    # strictly feasible starting point for the linear limits
    sell_span = float(span[~buy].sum())
    sell_frac = min(0.5, 0.5 * spare / sell_span) if sell_span > 0.0 else 0.0
    x = low.copy()
    x[~buy] = low[~buy] + sell_frac * span[~buy]
    room = budget + float(x[~buy].sum())
    if room <= 1e-9:
        return None
    buy_span = float(span[buy].sum())
    if buy_span > 0.0:
        buy_frac = min(0.5, 0.25 * spare / buy_span, 0.5 * room / buy_span)
        x[buy] = low[buy] + buy_frac * span[buy]

    trade_map = np.zeros((n, m))
    trade_map[asset, np.arange(m)] = sign
    rows = np.vstack([np.ones(m), sign])
    rhs = np.array([turnover_left, budget])

    def risk_of(v: np.ndarray) -> float:
        w = base + trade_map @ v
        return float(w @ risk_matrix @ w)

    if risk_of(x) >= 0.999:
        x = _barrier(x, low, high, rows, rhs, base, trade_map, risk_matrix, None)
        if risk_of(x) >= 1.0:
            return base + trade_map @ x

    linear = COST - sign * alpha[asset]
    x = _barrier(x, low, high, rows, rhs, base, trade_map, risk_matrix, linear)
    return base + trade_map @ x


def _optimise(alpha: np.ndarray, cov: np.ndarray, pre: np.ndarray) -> np.ndarray:
    """Target weights under the rules' bounds, trading limits and risk cap."""
    risk_matrix = cov / VOL_CAP ** 2
    cap = np.where(
        pre > MAX_WEIGHT, np.maximum(MAX_WEIGHT, pre - MAX_TRADE), MAX_WEIGHT
    )
    lower = np.maximum(0.0, pre - MAX_TRADE)
    upper = np.maximum(np.minimum(cap, pre + MAX_TRADE), lower)

    w = _solve_trades(alpha, risk_matrix, pre, lower, upper)
    if w is None:
        w = np.minimum(pre, upper)
    w = np.clip(w, lower, upper)

    turnover = float(np.abs(w - pre).sum())
    if turnover > MAX_TURNOVER:
        w = pre + (w - pre) * (MAX_TURNOVER / turnover)
    risk = float(w @ risk_matrix @ w)
    if risk > 1.0:
        w = w / np.sqrt(risk)
    total = float(w.sum())
    if total > 1.0:
        w = w / total
    return np.where(w < MIN_WEIGHT, 0.0, w)


math_inf = float("inf")


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "VTV", "VUG", "MDY", "IWM", "SCHD", "USMV", "QUAL",
        "XLK", "XLV", "XLF", "XLY", "XLI", "XLP", "XLE", "XLU", "XLB", "IBB", "IYR",
        "EWJ", "EWG", "EWU", "EWA", "EWH", "EWS", "EWZ", "EWT", "EWY", "EWP",
        "EWW", "EWI", "EWD", "EWL", "EWC",
        "AGG", "TLT", "IEF", "TIP", "MUB", "LQD", "LQDH", "HYG", "BNDX", "EMB",
        "IAGG", "VWOB",
        "GLD", "SLV", "PPLT", "CPER", "USO", "UGA", "CORN", "WEAT", "SOYB", "CANE",
    ]
    rebalance = "M"
    lookback = HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        window = prices.reindex(columns=self.universe).ffill().iloc[-HISTORY:]
        if len(window) < HISTORY:
            return target

        values = window.to_numpy(dtype=float)
        eligible = np.all(np.isfinite(values) & (values > 0.0), axis=0)
        if int(eligible.sum()) < MIN_ELIGIBLE:
            return target

        names = [t for t, ok in zip(self.universe, eligible) if ok]
        px = values[:, eligible]
        pre = np.array([max(float(ctx.holdings.get(t, 0.0)), 0.0) for t in names])

        w = _optimise(_forecasts(px), _covariance(px), pre)
        for ticker, weight in zip(names, w):
            target[ticker] = float(weight)
        return target
