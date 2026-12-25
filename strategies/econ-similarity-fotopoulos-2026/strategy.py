"""Factor timing by economic similarity (mean-variance).

Paper: Fotopoulos, A. (2026), "Mean Variance and Black-Litterman Portfolio
Construction Based On Economic Similarity", SSRN. doi:10.2139/ssrn.7808204

Rules (meta.json "rules"):
1. Decide at each month-end close T, using at most the last 700 sessions of data.
   Carry forward any missing signal value from the previous session.
2. Factor return series (long leg minus short leg): market = IWB; size = IWM
   minus IWB; value = IWD minus IWF; profitability = QUAL minus IWB; investment
   = USMV minus IWB; momentum = MTUM minus IWB.
3. Seven economic indicators at any session s: (1) log change of ^GSPC over 252
   sessions; (2) change over 252 sessions of the yield-curve slope ^TNX minus
   ^IRX; (3) log change of USO over 252 sessions; (4) log change of CPER over
   252 sessions; (5) change of ^IRX over 252 sessions; (6) change of ^VIX over
   252 sessions; (7) the correlation of daily returns of IWB and IEF over the
   252 sessions ending at s.
4. Training observations: sessions s = T - 21 - 5k for k = 0, 1, 2, ... as long
   as all indicators can be computed at s. The features are the seven indicators
   at s. The target for each factor is its return from s to s+21: the long leg's
   21-session price return minus the short leg's (for the market, the IWB return
   alone). If there are fewer than 40 observations, hold no position.
5. Standardise each indicator with the mean and standard deviation across the
   training observations plus the current state at T, and clip to [-3, 3].
6. Observation weight for factor f = similarity x recency x magnitude.
   Similarity = exp(-d / median d), where d is the Euclidean distance between the
   standardised state at s and at T and the median is over all training
   observations. Recency = 0.5^((T - s) / 252), with T - s in sessions.
   Magnitude = 1 + min(|y - eq| / sd, 2), where y is the observation's target and
   eq and sd are the unweighted mean and standard deviation of factor f's targets
   over the training observations. Normalise the weights to sum to 1.
7. For each factor, fit a random forest regression of 200 trees. Each tree is
   grown on a bootstrap sample of the same size as the training set, drawn with
   replacement with probabilities equal to the observation weights. At each
   split, 3 of the 7 indicators are chosen at random and the split with the
   largest reduction in squared error is used. Maximum depth is 3 and the minimum
   leaf size is 5 sampled observations. Leaf values are the mean target. The
   random seed is fixed. The forecast mu_f is the average prediction of the trees
   at the state at T. No shrinkage toward equilibrium is applied.
8. Covariance: the sample covariance of the six factors' daily returns (long leg
   return minus short leg return) over the last 252 sessions, multiplied by 21.
   Set all off-diagonal elements to 90% of their sample value.
9. Factor weights w = inverse(covariance) x mu, rescaled so that the forecast
   annualised volatility sqrt(12 x w' x covariance x w) equals 10%. If mu is all
   zero, hold no position.
10. Translate to ETFs: IWB = w_market - w_size - w_profitability - w_investment
    - w_momentum; IWM = w_size; IWD = w_value; IWF = -w_value; QUAL =
    w_profitability; USMV = w_investment; MTUM = w_momentum.
11. If the sum of absolute ETF weights exceeds 2, scale all weights down
    proportionally to a sum of 2. IEF, USO, CPER, ^GSPC, ^TNX, ^IRX and ^VIX
    always have weight 0. Uninvested capital is held as cash.

Implementation notes
* The engine does not allow numpy's random module, so the fixed-seed random
  numbers for rule 7 come from a SplitMix64 generator written here. It is
  re-created on every call from SEED plus the factor index, so results do not
  depend on call order.
* Only the branch of each tree that contains the state at T is grown: the other
  branches cannot affect the forecast.
* A split threshold is the midpoint between two adjacent distinct values. If none
  of the 3 chosen indicators allows a split with 5 observations on each side,
  the node is a leaf.
* Standard deviations are sample ones (ddof = 1). A zero standard deviation gives
  a standardised value of 0 (rule 5) or a magnitude of 1 (rule 6). A zero median
  distance gives a similarity of 1.
* Observations with a missing indicator or target are skipped. If the state at T
  is incomplete, no position is held.
* T and s are row positions in the price window. The engine's one forced initial
  decision is not a month-end; there the latest close is T.
* The gross exposure cap is applied with a negligible rounding margin.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (long leg, short leg): market, size, value, profitability, investment, momentum
FACTORS = [
    ("IWB", None),
    ("IWM", "IWB"),
    ("IWD", "IWF"),
    ("QUAL", "IWB"),
    ("USMV", "IWB"),
    ("MTUM", "IWB"),
]
SIGNALS = ["IEF", "USO", "CPER", "^GSPC", "^TNX", "^IRX", "^VIX"]

LONG_WINDOW = 252
HORIZON = 21
STEP = 5
MIN_OBS = 40
N_INDICATORS = 7
CLIP = 3.0
HALF_LIFE = 252.0
MAGNITUDE_CAP = 2.0

N_TREES = 200
MAX_FEATURES = 3
MAX_DEPTH = 3
MIN_LEAF = 5
SEED = 0

OFF_DIAGONAL_KEEP = 0.90
TARGET_VOL = 0.10
MAX_GROSS = 2.0


def _uniforms(seed: int, size: int) -> np.ndarray:
    """Deterministic SplitMix64 draws in [0, 1); integer overflow wraps."""
    z = np.arange(1, size + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)
    z = z + np.uint64(seed)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(np.float64) / float(2 ** 53)


def _indicators(data: dict[str, np.ndarray], iwb_ret: np.ndarray,
                ief_ret: np.ndarray, s: int) -> list[float]:
    """The seven indicators at row s (needs s >= 252)."""
    b = s - LONG_WINDOW
    spx, tnx, irx = data["^GSPC"], data["^TNX"], data["^IRX"]
    uso, cper, vix = data["USO"], data["CPER"], data["^VIX"]
    # Returns ending at sessions b+1 ... s are elements b ... s-1.
    corr = np.corrcoef(iwb_ret[b:s], ief_ret[b:s])[0, 1]
    return [
        float(np.log(spx[s] / spx[b])),
        float((tnx[s] - irx[s]) - (tnx[b] - irx[b])),
        float(np.log(uso[s] / uso[b])),
        float(np.log(cper[s] / cper[b])),
        float(irx[s] - irx[b]),
        float(vix[s] - vix[b]),
        float(corr),
    ]


def _tree_predict(x: np.ndarray, y: np.ndarray, x_now: np.ndarray,
                  draws: np.ndarray) -> float:
    """Grow the path of one regression tree that contains x_now; return its leaf mean."""
    for depth in range(MAX_DEPTH):
        m = y.size
        if m < 2 * MIN_LEAF:
            break
        feats = np.argsort(draws[depth], kind="stable")[:MAX_FEATURES]
        cols = x[:, feats]
        order = np.argsort(cols, axis=0, kind="stable")
        x_sorted = np.take_along_axis(cols, order, axis=0)
        valid = x_sorted[MIN_LEAF - 1:m - MIN_LEAF] < x_sorted[MIN_LEAF:m - MIN_LEAF + 1]
        if not valid.any():
            break
        left_sum = np.cumsum(y[order], axis=0)[MIN_LEAF - 1:m - MIN_LEAF]
        n_left = np.arange(MIN_LEAF, m - MIN_LEAF + 1)[:, None]
        total = y.sum()
        # Reduction in squared error of every candidate split.
        gain = (left_sum ** 2 / n_left
                + (total - left_sum) ** 2 / (m - n_left)
                - total ** 2 / m)
        gain = np.where(valid, gain, -np.inf)
        row, col = divmod(int(np.argmax(gain)), MAX_FEATURES)
        cut = row + MIN_LEAF - 1
        threshold = 0.5 * (x_sorted[cut, col] + x_sorted[cut + 1, col])
        feat = feats[col]
        goes_left = x[:, feat] <= threshold
        keep = goes_left if x_now[feat] <= threshold else ~goes_left
        x, y = x[keep], y[keep]
    return float(y.mean())


def _forest_forecast(x: np.ndarray, y: np.ndarray, x_now: np.ndarray,
                     prob: np.ndarray, seed: int) -> float:
    """Average prediction at x_now of trees grown on weighted bootstrap samples."""
    n = y.size
    per_tree = n + MAX_DEPTH * N_INDICATORS
    u = _uniforms(seed, N_TREES * per_tree).reshape(N_TREES, per_tree)
    cdf = np.cumsum(prob)
    total = 0.0
    for tree in range(N_TREES):
        idx = np.searchsorted(cdf, u[tree, :n] * cdf[-1], side="right")
        idx = np.minimum(idx, n - 1)
        draws = u[tree, n:].reshape(MAX_DEPTH, N_INDICATORS)
        total += _tree_predict(x[idx], y[idx], x_now, draws)
    return total / N_TREES


class Strategy(BaseStrategy):
    universe = [
        "IWB", "IWM", "IWD", "IWF", "QUAL", "USMV", "MTUM",
        "IEF", "USO", "CPER", "^GSPC", "^TNX", "^IRX", "^VIX",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices.copy()
        filled[SIGNALS] = filled[SIGNALS].ffill()
        data = {t: filled[t].to_numpy(dtype=float) for t in self.universe}
        now = len(filled) - 1
        if now < LONG_WINDOW:
            return {}

        iwb_ret = data["IWB"][1:] / data["IWB"][:-1] - 1.0
        ief_ret = data["IEF"][1:] / data["IEF"][:-1] - 1.0

        state_now = np.array(_indicators(data, iwb_ret, ief_ret, now))
        if not np.isfinite(state_now).all():
            return {}

        # Training observations.
        rows: list[int] = []
        states: list[list[float]] = []
        targets: list[list[float]] = []
        for s in range(now - HORIZON, LONG_WINDOW - 1, -STEP):
            state = _indicators(data, iwb_ret, ief_ret, s)
            target = []
            for long_leg, short_leg in FACTORS:
                value = data[long_leg][s + HORIZON] / data[long_leg][s] - 1.0
                if short_leg is not None:
                    value -= data[short_leg][s + HORIZON] / data[short_leg][s] - 1.0
                target.append(float(value))
            if np.isfinite(state).all() and np.isfinite(target).all():
                rows.append(s)
                states.append(state)
                targets.append(target)
        n_obs = len(rows)
        if n_obs < MIN_OBS:
            return {}

        # Standardise over the training observations plus the state at T.
        panel = np.vstack([np.array(states), state_now])
        mean = panel.mean(axis=0)
        std = panel.std(axis=0, ddof=1)
        z = np.where(std > 0.0, (panel - mean) / np.where(std > 0.0, std, 1.0), 0.0)
        z = np.clip(z, -CLIP, CLIP)
        x_train, x_now = z[:-1], z[-1]

        distance = np.sqrt(((x_train - x_now) ** 2).sum(axis=1))
        median = float(np.median(distance))
        similarity = np.exp(-distance / median) if median > 0.0 else np.ones(n_obs)
        recency = 0.5 ** ((now - np.array(rows)) / HALF_LIFE)

        y_all = np.array(targets)
        mu = np.zeros(len(FACTORS))
        for f in range(len(FACTORS)):
            y = y_all[:, f]
            sd = float(y.std(ddof=1))
            if sd > 0.0:
                magnitude = 1.0 + np.minimum(np.abs(y - y.mean()) / sd, MAGNITUDE_CAP)
            else:
                magnitude = np.ones(n_obs)
            prob = similarity * recency * magnitude
            prob = prob / prob.sum()
            mu[f] = _forest_forecast(x_train, y, x_now, prob, SEED + f)
        if not np.isfinite(mu).all() or not np.any(mu != 0.0):
            return {}

        # Covariance of daily factor returns over the last 252 sessions.
        daily = []
        for long_leg, short_leg in FACTORS:
            long_px = data[long_leg][-(LONG_WINDOW + 1):]
            ret = long_px[1:] / long_px[:-1] - 1.0
            if short_leg is not None:
                short_px = data[short_leg][-(LONG_WINDOW + 1):]
                ret = ret - (short_px[1:] / short_px[:-1] - 1.0)
            daily.append(ret)
        sample = np.cov(np.array(daily), ddof=1) * HORIZON
        if not np.isfinite(sample).all() or not (np.diag(sample) > 0.0).all():
            return {}
        cov = sample * OFF_DIAGONAL_KEEP
        np.fill_diagonal(cov, np.diag(sample))

        raw = np.linalg.solve(cov, mu)
        variance = 12.0 * float(raw @ cov @ raw)
        if not math.isfinite(variance) or variance <= 0.0:
            return {}
        market, size, value, profit, invest, momentum = (
            float(v) for v in raw * (TARGET_VOL / math.sqrt(variance))
        )

        etf = {
            "IWB": market - size - profit - invest - momentum,
            "IWM": size,
            "IWD": value,
            "IWF": -value,
            "QUAL": profit,
            "USMV": invest,
            "MTUM": momentum,
        }
        gross = sum(abs(w) for w in etf.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross * (1.0 - 1e-12)
            etf = {t: w * scale for t, w in etf.items()}
        return etf
