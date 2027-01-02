"""Walk-forward moving-average trend with volatility targeting on QQQ.

Paper: Gundogan, D. A. (2026), "Surviving the Fee Wall: A Deflated-Sharpe,
Overfitting-Aware Benchmark of Retail Algorithmic Trading Strategies for
Sub-$5,000 Accounts", Zenodo. doi:10.5281/zenodo.21187189

Rules (meta.json "rules"):
1. Trade QQQ only, on daily adjusted closes. At every session close decide a
   target weight between 0 (all cash) and 1. Never short and never use leverage.
2. Signal: compute a fast and a slow exponential moving average of daily closes
   (EMA with the given span in sessions, recursive form, using all history so
   far; choosing EMA rather than SMA is our choice). The position is on when
   fast EMA > slow EMA x (1 + entry band), otherwise the weight is 0 (this
   reading of the entry band, applied both to entering and to staying in, is our
   choice). The rule is expected to be in cash a substantial part of the time,
   roughly a third or more.
3. Size: when the signal is on, weight = min(1, volatility target / realised
   volatility), where realised volatility is the standard deviation of the last
   20 daily returns times the square root of 252 (the 20-session window is our
   choice). The weight is updated daily.
4. Parameters (four): fast span, an integer from 5 to 50 drawn log-uniformly;
   slow span, an integer from 20 to 200 drawn log-uniformly and greater than
   twice the fast span; annualised volatility target, uniform from 5% to 20%;
   entry band, uniform from 0% to 2%.
5. Anchored walk-forward: split the calendar into two-month blocks (Jan-Feb,
   Mar-Apr, and so on; this alignment is our choice). Parameters for a block are
   fitted on every session from the first date of the data (January 2015) up to
   the last session before the block, so the in-sample start stays fixed and the
   window grows by two months each time. The first in-sample window is six months
   long (January to June 2015), the first fitted block is July-August 2015, and
   the weight is 0 before it. Parameters stay fixed throughout the block.
6. Fitting objective: pick the parameter set with the highest annualised Sharpe
   ratio of daily strategy returns over the whole in-sample window, net of 10
   basis points per unit of weight traded (this charge is used only to choose
   parameters). In that evaluation, the weight decided at one close earns the
   return from the next close to the close after it.
7. Search: for each block, evaluate 50 parameter sets drawn at random from the
   ranges above with a fixed, block-specific seed and keep the best (random
   search replaces the paper's TPE sampler; our choice).

Implementation notes
* The block is that of the decision date. Its parameters depend only on the
  block and on closes before its first session, so every decision in a block
  picks the same set. No state is kept: the fit is repeated at each decision.
* Random draws come from a SplitMix64 generator written here, seeded with
  42 + year * 6 + block index (0-5). Each candidate draws fast, slow, volatility
  target and band in that order. Integer spans are round(exp(uniform(log lo,
  log hi))); the slow span's lower bound is max(20, 2 * fast + 1).
* In the fit, the return dated k is weight[k-2] * return[k] less 10 bps times the
  change from weight[k-3] to weight[k-2]. All returns in the window count,
  including the zeros while out of the market. The Sharpe ratio has no risk-free
  rate. A candidate whose returns have zero variance scores minus infinity, ties
  go to the first drawn, and if no candidate ever invests the block is in cash.
* The weight is 0 until 20 daily returns exist.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
VOL_WINDOW = 20
ANNUAL = 252.0
FAST_RANGE = (5, 50)
SLOW_RANGE = (20, 200)
TARGET_RANGE = (0.05, 0.20)
BAND_RANGE = (0.0, 0.02)
MAX_WEIGHT = 1.0
FIT_COST = 0.001
N_CANDIDATES = 50
BASE_SEED = 42
FIRST_BLOCK_START = pd.Timestamp("2015-07-01")
MASK_64 = (1 << 64) - 1

Params = tuple[int, int, float, float]  # fast span, slow span, vol target, entry band


def _uniforms(seed: int, count: int) -> list[float]:
    """Deterministic uniforms on [0, 1) from a SplitMix64 sequence."""
    state = seed & MASK_64
    draws = []
    for _ in range(count):
        state = (state + 0x9E3779B97F4A7C15) & MASK_64
        z = state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK_64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK_64
        z ^= z >> 31
        draws.append((z >> 11) / float(1 << 53))
    return draws


def _log_uniform_int(u: float, low: int, high: int) -> int:
    return int(round(math.exp(math.log(low) + u * (math.log(high) - math.log(low)))))


def _candidates(seed: int) -> list[Params]:
    u = _uniforms(seed, 4 * N_CANDIDATES)
    out = []
    for i in range(N_CANDIDATES):
        u_fast, u_slow, u_target, u_band = u[4 * i:4 * i + 4]
        fast = _log_uniform_int(u_fast, *FAST_RANGE)
        slow = _log_uniform_int(u_slow, max(SLOW_RANGE[0], 2 * fast + 1), SLOW_RANGE[1])
        target = TARGET_RANGE[0] + u_target * (TARGET_RANGE[1] - TARGET_RANGE[0])
        band = BAND_RANGE[0] + u_band * (BAND_RANGE[1] - BAND_RANGE[0])
        out.append((fast, slow, target, band))
    return out


def _target_weights(close: pd.Series, vol: np.ndarray, params: Params) -> np.ndarray:
    """The target weight decided at every close of ``close``."""
    fast_span, slow_span, target, band = params
    fast = close.ewm(span=fast_span, adjust=False).mean().to_numpy()
    slow = close.ewm(span=slow_span, adjust=False).mean().to_numpy()
    with np.errstate(divide="ignore"):
        size = np.minimum(MAX_WEIGHT, target / vol)
    return np.where((fast > slow * (1.0 + band)) & np.isfinite(vol), size, 0.0)


def _net_sharpe(weights: np.ndarray, returns: np.ndarray) -> float:
    held = np.zeros(len(weights))
    held[2:] = weights[:-2]
    net = held[1:] * returns[1:] - FIT_COST * np.abs(np.diff(held))
    spread = float(net.std(ddof=1))
    if not spread > 0.0:
        return -math.inf
    return float(net.mean()) / spread * math.sqrt(ANNUAL)


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "D"
    lookback = 126
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        block = (ctx.date.month - 1) // 2
        block_start = pd.Timestamp(year=ctx.date.year, month=2 * block + 1, day=1)
        if block_start < FIRST_BLOCK_START:
            return {TICKER: 0.0}

        returns = close.pct_change()
        vol = (returns.rolling(VOL_WINDOW).std() * math.sqrt(ANNUAL)).to_numpy()

        # Fit on the sessions before the block only.
        n = int((close.index < block_start).sum())
        if n <= VOL_WINDOW:
            return {TICKER: 0.0}
        fit_close = close.iloc[:n]
        fit_returns = returns.to_numpy()[:n]
        fit_vol = vol[:n]

        best: Params | None = None
        best_score = -math.inf
        for params in _candidates(BASE_SEED + ctx.date.year * 6 + block):
            score = _net_sharpe(_target_weights(fit_close, fit_vol, params), fit_returns)
            if score > best_score:
                best, best_score = params, score
        if best is None:
            return {TICKER: 0.0}

        return {TICKER: float(_target_weights(close, vol, best)[-1])}
