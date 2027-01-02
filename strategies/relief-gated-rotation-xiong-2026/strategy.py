"""Relief-gated relative rotation between QQQ and DIA.

Paper: Xiong, Z. (2026), "Relief-Gated Relative Rotation for QQQ-DIA Allocation:
Globally Screened Relative States, Fixed Position Mapping, Incremental
Interaction Admission, and Walk-Forward Validation". arXiv:2607.06117

Rules (meta.json "rules"):
1. Trade only QQQ and DIA. SPY, HYG, SHY, ^VIX and ^TNX are signals and always
   have weight 0. The portfolio is always fully invested: the QQQ weight is
   between 0 and 1 and DIA gets the rest, with no cash, short positions or
   leverage.
2. Relative states on each session s. rel_mom126 = z of [(QQQ(s)/QQQ(s-126) - 1)
   - (DIA(s)/DIA(s-126) - 1)] (return difference is our choice). rel_reversal =
   z of the drawdown depth of the ratio R = QQQ/DIA, depth(s) = 1 - R(s)/max(R up
   to s) (running peak over all history is our choice).
3. Macro states. rate_relief = -z of (^TNX(s) - ^TNX(s-21)). spy_drawdown = z of
   1 - SPY(s)/max(SPY up to s). high_vix = z of the VIX percentile, where the
   percentile is the share of all ^VIX closes up to s that are at or below the
   close on s (our choice). low_vix = -high_vix. vix_relief = -z of (^VIX(s) -
   ^VIX(s-21)). credit_relief = z of [(HYG(s)/HYG(s-21) - 1) - (SHY(s)/SHY(s-21)
   - 1)]. credit_stress = -credit_relief.
4. z(v)(s) is expanding standardisation: (v(s) minus the mean of all v up to s)
   divided by the standard deviation of all v up to s, with at least 252
   observations. Each interaction is the product of its standardised states,
   standardised again with z. The 252 minimum is also used for interactions,
   group scores and the final score (our choice for these).
5. Signals and fixed signs. Main: +rate_relief. Nine pairs:
   -vix_relief*credit_stress, -rel_mom126*credit_relief, -rate_relief*low_vix,
   -rate_relief*credit_relief, -rel_reversal*high_vix,
   +rate_relief*spy_drawdown, +rel_reversal*rate_relief,
   -credit_relief*credit_stress, +rel_reversal*credit_relief. Two triples:
   -rel_mom126*rel_reversal*rate_relief,
   +rel_reversal*rate_relief*spy_drawdown. The sign multiplies the standardised
   interaction.
6. Group scores: S_main = z(+rate_relief), S_ix2 = z(simple mean of the nine
   signed pairs), S_ix3 = z(simple mean of the two signed triples). A group score
   exists only when all its members exist (our choice). For weights (a, b, c),
   S = a*S_main + b*S_ix2 + c*S_ix3 and Z = z(S).
7. Weight mapping: raw QQQ target u(s) = 0.5 + 0.50*tanh(Z(s)/0.75), with
   u(s) = 0.5 while Z is missing (our choice). Smoothed weight
   w(s) = 0.95*w(s-1) + 0.05*u(s), recursive from a starting value of 0.5 (our
   choice). The code adds no further lag, because the engine already trades after
   the decision.
8. Walk-forward: sessions are numbered from 0 at the first session of the price
   data. Test block k covers sessions 756+63k to 756+63k+62. For each block,
   choose a, b and c, each from {0.25, 0.50, 0.75, 1.00} (64 combinations),
   using only the 756 sessions just before the block. The signal list, signs and
   mapping never change.
9. Selection score for each combination, using its own w path over the whole
   history. Daily training return p(s) = w(s-1)*rQQQ(s) + (1-w(s-1))*rDIA(s) -
   0.001*2*|w(s-1)-w(s-2)| (the paper's own cost convention, used only to rank
   candidates). Score = mean(p)/std(p)*sqrt(252) - 0.05*max(0, T - 3.0), where
   T = 252*mean(2*|w(s-1)-w(s-2)|). Sharpe as the base score and the 0.05
   penalty size are our choices. Take the highest score. Ties, a training window
   with no valid Z, and sessions before block 0 use a = b = c = 1 (our choice).
10. Trade every session. The live path takes u(s) from the weights chosen for the
    block that contains s, and smooths it continuously across blocks:
    w(t) = 0.95*w(t-1) + 0.05*u(t) (carrying the weight across blocks is our
    choice). On decision date t, return QQQ = w(t), DIA = 1 - w(t), all other
    tickers 0.

Implementation notes
* expanding = True: prices always start on the same first session, so block
  numbers and expanding statistics are the same on every call. Everything is
  causal and is rebuilt from the prices on each call (no state is kept).
* Missing ^VIX and ^TNX values are forward-filled.
* Standard deviations use ddof = 1; a zero standard deviation gives a missing z.
* The first Z needs 1,131 sessions (126 + four chained 252-observation minimums),
  so lookback = 1135.
* The first two sessions have no p(s) (no return or lagged weight) and are
  skipped in the training score.
* (1, 1, 1) is the first candidate, and the first candidate within 1e-12 of the
  best score wins, so ties (including combinations that are multiples of each
  other, up to rounding) go to it.
* w(s) is an exponential average with adjust=False. u(0) is 0.5 (no Z yet), so
  this is the recursion from a starting value of 0.5.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 126
CHANGE_WINDOW = 21
MIN_OBS = 252
TANH_SCALE = 0.75
SMOOTH = 0.05
TRAIN = 756
BLOCK = 63
COST = 0.001
TURNOVER_FREE = 3.0
PENALTY = 0.05
ANNUAL = 252.0
TIE_TOL = 1e-12

GRID = (0.25, 0.50, 0.75, 1.00)
ALL_ONES = (1.0, 1.0, 1.0)
CANDIDATES = np.array(
    [ALL_ONES] + [(a, b, c) for a in GRID for b in GRID for c in GRID if (a, b, c) != ALL_ONES]
)


def _z(values: pd.Series | pd.DataFrame) -> pd.Series | pd.DataFrame:
    """Expanding standardisation with at least MIN_OBS observations."""
    window = values.expanding(min_periods=MIN_OBS)
    std = window.std()
    return (values - window.mean()) / std.where(std > 0.0)


def _group_scores(prices: pd.DataFrame) -> tuple[pd.Series, pd.Series, pd.Series]:
    """S_main, S_ix2 and S_ix3 on every session."""
    qqq = prices["QQQ"]
    dia = prices["DIA"]
    spy = prices["SPY"]
    hyg = prices["HYG"]
    shy = prices["SHY"]
    vix = prices["^VIX"].ffill()
    tnx = prices["^TNX"].ffill()

    rel_mom = _z((qqq / qqq.shift(MOM_WINDOW) - 1.0) - (dia / dia.shift(MOM_WINDOW) - 1.0))
    ratio = qqq / dia
    rel_rev = _z(1.0 - ratio / ratio.cummax())

    rate_relief = -_z(tnx - tnx.shift(CHANGE_WINDOW))
    spy_dd = _z(1.0 - spy / spy.cummax())
    high_vix = _z(vix.expanding().rank(method="max", pct=True))
    low_vix = -high_vix
    vix_relief = -_z(vix - vix.shift(CHANGE_WINDOW))
    credit_relief = _z((hyg / hyg.shift(CHANGE_WINDOW) - 1.0) - (shy / shy.shift(CHANGE_WINDOW) - 1.0))
    credit_stress = -credit_relief

    pairs = [
        -_z(vix_relief * credit_stress),
        -_z(rel_mom * credit_relief),
        -_z(rate_relief * low_vix),
        -_z(rate_relief * credit_relief),
        -_z(rel_rev * high_vix),
        _z(rate_relief * spy_dd),
        _z(rel_rev * rate_relief),
        -_z(credit_relief * credit_stress),
        _z(rel_rev * credit_relief),
    ]
    triples = [
        -_z(rel_mom * rel_rev * rate_relief),
        _z(rel_rev * rate_relief * spy_dd),
    ]

    s_main = _z(rate_relief)
    s_ix2 = _z(pd.concat(pairs, axis=1).mean(axis=1, skipna=False))
    s_ix3 = _z(pd.concat(triples, axis=1).mean(axis=1, skipna=False))
    return s_main, s_ix2, s_ix3


def _live_targets(z: np.ndarray, u: np.ndarray, r_qqq: np.ndarray, r_dia: np.ndarray) -> np.ndarray:
    """u(s) on the live path: the walk-forward choice of (a, b, c) block by block."""
    n = len(u)
    live = u[:, 0].copy()  # (1, 1, 1) before block 0
    if n <= TRAIN:
        return live

    # Each candidate's own smoothed path, training returns and turnover.
    w = pd.DataFrame(u).ewm(alpha=SMOOTH, adjust=False).mean().to_numpy()
    held = w[1:-1]
    trade = 2.0 * np.abs(held - w[:-2])
    returns = np.full(w.shape, np.nan)
    turnover = np.full(w.shape, np.nan)
    returns[2:] = held * r_qqq[2:, None] + (1.0 - held) * r_dia[2:, None] - COST * trade
    turnover[2:] = trade

    for start in range(TRAIN, n, BLOCK):
        train = slice(start - TRAIN, start)
        if not np.isfinite(z[train, 0]).any():
            continue  # stays at (1, 1, 1)
        p = returns[train]
        mean = np.nanmean(p, axis=0)
        std = np.nanstd(p, axis=0, ddof=1)
        sharpe = np.where(std > 0.0, mean / np.where(std > 0.0, std, 1.0), np.nan) * np.sqrt(ANNUAL)
        annual_turnover = ANNUAL * np.nanmean(turnover[train], axis=0)
        score = sharpe - PENALTY * np.maximum(0.0, annual_turnover - TURNOVER_FREE)
        score = np.where(np.isfinite(score), score, -np.inf)
        best = int(np.argmax(score >= score.max() - TIE_TOL))
        live[start:start + BLOCK] = u[start:start + BLOCK, best]
    return live


class Strategy(BaseStrategy):
    universe = ["QQQ", "DIA", "SPY", "HYG", "SHY", "^VIX", "^TNX"]
    rebalance = "D"
    lookback = 1135
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        s_main, s_ix2, s_ix3 = _group_scores(prices)

        # S and Z for all 64 weight combinations (one column each).
        score = (
            s_main.to_numpy()[:, None] * CANDIDATES[:, 0]
            + s_ix2.to_numpy()[:, None] * CANDIDATES[:, 1]
            + s_ix3.to_numpy()[:, None] * CANDIDATES[:, 2]
        )
        z = _z(pd.DataFrame(score)).to_numpy()
        u = np.where(np.isfinite(z), 0.5 + 0.5 * np.tanh(z / TANH_SCALE), 0.5)

        r_qqq = prices["QQQ"].pct_change().to_numpy()
        r_dia = prices["DIA"].pct_change().to_numpy()
        live = _live_targets(z, u, r_qqq, r_dia)
        w_qqq = float(pd.Series(live).ewm(alpha=SMOOTH, adjust=False).mean().iloc[-1])

        target = {ticker: 0.0 for ticker in self.universe}
        target["QQQ"] = w_qqq
        target["DIA"] = 1.0 - w_qqq
        return target
