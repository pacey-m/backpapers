"""Safe-First Risk Governance: trend confluence, correlation filter, half-Kelly
and a Monte Carlo ruin gate.

Paper: Anwar, M. S. (2026), "Safe First Dialectical Multiagent Risk Governance:
Nonlinear Complementarity of Adversarial Consensus, Fractional Kelly Sizing, and
Portfolio Monte Carlo Ruin Control", Zenodo. doi:10.5281/zenodo.24864470

Rules (meta.json "rules"):
1. Each session after the close, compute all signals from closes up to and
   including that session; the engine fills trades at the next session's close.
   Strategy NAV tracking (rule 9) needs 200 sessions of history before the first
   decision.
2. Trend confluence (per ETF): score one point for each true condition:
   (a) close > 20-session SMA; (b) 20-session SMA > 50-session SMA;
   (c) 50-session SMA > 200-session SMA. Confluence c = score / 3.
3. Bullish vote: an ETF is a candidate if its score is at least 2 of 3.
4. Bearish veto: a candidate is vetoed if any of these holds: (a) its 14-session
   RSI (Wilder smoothing) is above 75; (b) its 20-session realised volatility of
   daily log returns exceeds 1.5 times the median of that 20-session volatility
   over the last 120 sessions; (c) its close is below its lowest close of the
   previous 10 sessions.
5. Arbiter: an ETF becomes eligible only if it is a candidate and is not vetoed,
   and is not within a 5-session re-entry block after a Chandelier stop. An ETF
   already held stays eligible as long as its score is at least 1 and the
   Chandelier stop has not been hit; the veto applies only to new entries.
6. Correlation filter: sort eligible ETFs by descending confluence, ties by
   descending 60-session return. Accept an ETF only if the correlation of its
   30-session daily simple returns with every already accepted ETF is below 0.70.
7. Half-Kelly sizing: mu and var of daily simple returns over 60 sessions;
   k = mu / var (0 if negative); w = 0.5 * k * c, capped at 0.25. Drop w = 0.
   If the sum exceeds 1, scale down to sum to 1. The rest is cash.
8. Monte Carlo ruin gate: 250-session matrix of the accepted ETFs' daily simple
   returns; 2,000 paths of 20 days by resampling whole rows with replacement,
   seed 12345 + decision date ordinal. Record each path's max drawdown. If more
   than 5% of paths draw down at least 10%, multiply all weights by 0.8 and
   repeat, at most 15 iterations.
9. Chandelier trailing stop: ATR proxy = mean absolute daily close change over
   22 sessions. If close < highest close since entry - 3 x ATR proxy, weight 0;
   no re-entry for the next 5 sessions.
10. Circuit breaker: internal NAV updated by sum(previous target weight x daily
    simple return), with a running peak. At a 10% drawdown from the peak, all
    weights are 0 for 20 sessions; after the lockout the peak is reset to the
    current internal NAV.
11. Return the full target weight vector every session; long-only, gross <= 1.

Implementation notes
* The strategy may keep no state between calls, so the path-dependent state
  (internal NAV, peak, lockout, entries, highest close since entry, re-entry
  blocks, previous target weights) is rebuilt on every call by replaying the
  rules from flat over the last 200 sessions of the window (rule 1), ending at
  today's decision. The result is deterministic, but the replay restarts every
  call, so it can differ from the engine's actual path history that is older
  than 200 sessions.
* The internal NAV uses the previous session's target weights times today's
  return (the rule's formula); the engine's one-session execution lag is not
  modelled inside it.
* The lockout covers the trip session and the 19 after it (20 sessions of zero
  weights); on the last lockout session the peak is reset to the internal NAV.
* A stop on session s blocks re-entry on sessions s+1..s+5.
* The stop is close-based (checked on daily closes). "Highest close since entry"
  includes the close of the entry decision session.
* The validator forbids np.random, so the bootstrap draws come from a
  deterministic SplitMix64 hash seeded with 12345 + the date's ordinal instead of
  numpy's default_rng. The resampling scheme is the same; the exact draws differ.
* Rows with a missing return are dropped from the Monte Carlo matrix; with fewer
  than 60 usable rows the strategy holds nothing that session.
* An ETF needs 250 sessions of history and finite indicators to be eligible.
  Variances use ddof=1; a zero or NaN variance gives weight 0; a NaN correlation
  (e.g. a flat series) counts as not below 0.70.
* lookback = 460: 200 replay sessions plus 260 rows of warm-up before the first
  replayed session (200-session SMA, 250-return Monte Carlo matrix).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["SPY", "QQQ", "IWM", "DIA", "EEM", "EIDO",
            "GLD", "SLV", "USO", "UNG", "DBA", "CPER"]

SIM_SESSIONS = 200
MIN_HISTORY = 250
SMA_FAST, SMA_MID, SMA_SLOW = 20, 50, 200
RSI_N, RSI_MAX = 14, 75.0
VOL_N, VOL_MED_N, VOL_MULT = 20, 120, 1.5
BREAKDOWN_N = 10
RET_RANK_N = 60
CORR_N, CORR_MAX = 30, 0.70
KELLY_N, KELLY_FRACTION, MAX_W = 60, 0.5, 0.25
MC_N, MC_MIN_ROWS, MC_PATHS, MC_HORIZON = 250, 60, 2000, 20
MC_RUIN_DD, MC_MAX_PROB, MC_STEP, MC_MAX_ITERS = 0.10, 0.05, 0.8, 15
MC_SEED = 12345
ATR_N, ATR_MULT, REENTRY_BLOCK = 22, 3.0, 5
BREAKER_DD, LOCKOUT = 0.10, 20


def _draw_indices(seed: int, count: int, n_rows: int) -> np.ndarray:
    """Deterministic uniform integers in [0, n_rows) from a SplitMix64 hash."""
    z = np.arange(1, count + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)
    z = z + np.uint64(seed)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z % np.uint64(n_rows)).astype(np.int64)


def _mc_scale(rets: np.ndarray, w: np.ndarray, seed: int) -> float:
    """Scale factor from the Monte Carlo ruin gate (rule 8)."""
    idx = _draw_indices(seed, MC_PATHS * MC_HORIZON, rets.shape[0])
    port = (rets[idx] @ w).reshape(MC_PATHS, MC_HORIZON)
    scale = 1.0
    for _ in range(MC_MAX_ITERS):
        equity = np.cumprod(1.0 + scale * port, axis=1)
        peak = np.maximum(np.maximum.accumulate(equity, axis=1), 1.0)
        max_dd = (1.0 - equity / peak).max(axis=1)
        if float((max_dd >= MC_RUIN_DD).mean()) > MC_MAX_PROB:
            scale *= MC_STEP
        else:
            break
    return scale


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "D"
    lookback = 460

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[UNIVERSE].astype(float)
        close = px.to_numpy()
        n, k = close.shape

        # Indicators over the whole window (row i uses closes up to i only).
        sma20 = px.rolling(SMA_FAST).mean().to_numpy()
        sma50 = px.rolling(SMA_MID).mean().to_numpy()
        sma200 = px.rolling(SMA_SLOW).mean().to_numpy()
        diff = px.diff()
        gain = diff.clip(lower=0.0).ewm(alpha=1.0 / RSI_N, adjust=False, min_periods=RSI_N).mean()
        loss = (-diff).clip(lower=0.0).ewm(alpha=1.0 / RSI_N, adjust=False, min_periods=RSI_N).mean()
        rsi = (100.0 - 100.0 / (1.0 + gain / loss)).where(loss > 0.0, 100.0)
        rsi = rsi.where(gain.notna() & loss.notna()).to_numpy()
        vol = np.log(px).diff().rolling(VOL_N).std()
        vol_med = vol.rolling(VOL_MED_N).median().to_numpy()
        vol = vol.to_numpy()
        low10 = px.shift(1).rolling(BREAKDOWN_N).min().to_numpy()
        ret60 = (px / px.shift(RET_RANK_N) - 1.0).to_numpy()
        atr = diff.abs().rolling(ATR_N).mean().to_numpy()
        ret = px.pct_change().to_numpy()

        valid = np.isfinite(sma200) & np.isfinite(sma50) & np.isfinite(sma20) & np.isfinite(close)
        score = ((close > sma20).astype(float) + (sma20 > sma50).astype(float)
                 + (sma50 > sma200).astype(float))
        score = np.where(valid, score, np.nan)

        ordinals = [ts.toordinal() for ts in prices.index]

        # Replay state.
        s0 = max(1, n - SIM_SESSIONS)
        prev_w = np.zeros(k)
        entry_idx = np.full(k, -1)
        block_until = np.full(k, -1)
        nav, peak, lockout_end = 1.0, 1.0, -1

        for i in range(s0, n):
            nav *= 1.0 + float(prev_w @ np.nan_to_num(ret[i]))
            peak = max(peak, nav)
            if i <= lockout_end:
                w = np.zeros(k)
                if i == lockout_end:
                    peak = nav
            elif nav <= (1.0 - BREAKER_DD) * peak:
                lockout_end = i + LOCKOUT - 1
                w = np.zeros(k)
            else:
                w = self._decide(i, close, score, rsi, vol, vol_med, low10, ret60,
                                 atr, ret, prev_w, entry_idx, block_until, ordinals[i])
            for j in range(k):
                if w[j] > 0.0 and prev_w[j] <= 0.0:
                    entry_idx[j] = i
                elif w[j] <= 0.0:
                    entry_idx[j] = -1
            prev_w = w

        return {t: float(prev_w[j]) for j, t in enumerate(UNIVERSE)}

    def _decide(self, i, close, score, rsi, vol, vol_med, low10, ret60, atr, ret,
                prev_w, entry_idx, block_until, ordinal) -> np.ndarray:
        k = close.shape[1]
        w = np.zeros(k)

        # Rule 9: Chandelier stops on held ETFs.
        held = prev_w > 0.0
        stopped = np.zeros(k, dtype=bool)
        for j in range(k):
            if held[j] and entry_idx[j] >= 0 and np.isfinite(atr[i, j]):
                highest = float(np.nanmax(close[entry_idx[j]:i + 1, j]))
                if close[i, j] < highest - ATR_MULT * atr[i, j]:
                    stopped[j] = True
                    block_until[j] = i + REENTRY_BLOCK

        # Rules 2-5: confluence, veto, arbiter.
        eligible = []
        for j in range(k):
            sc = score[i, j]
            if stopped[j] or not np.isfinite(sc) or i < MIN_HISTORY:
                continue
            if not np.isfinite(close[i - MIN_HISTORY, j]):
                continue
            if held[j]:
                if sc >= 1:
                    eligible.append(j)
                continue
            if i <= block_until[j] or sc < 2:
                continue
            inputs = (rsi[i, j], vol[i, j], vol_med[i, j], low10[i, j])
            if not all(np.isfinite(x) for x in inputs):
                continue
            veto = (rsi[i, j] > RSI_MAX or vol[i, j] > VOL_MULT * vol_med[i, j]
                    or close[i, j] < low10[i, j])
            if not veto:
                eligible.append(j)

        # Rule 6: correlation filter.
        def rank_key(j: int):
            r60 = ret60[i, j]
            return (-score[i, j], -(r60 if np.isfinite(r60) else -np.inf), j)

        r30 = ret[i - CORR_N + 1:i + 1]
        accepted: list[int] = []
        for j in sorted(eligible, key=rank_key):
            ok = True
            for a in accepted:
                x, y = r30[:, j], r30[:, a]
                if np.std(x) == 0.0 or np.std(y) == 0.0 or not (
                        np.all(np.isfinite(x)) and np.all(np.isfinite(y))):
                    ok = False
                    break
                if not float(np.corrcoef(x, y)[0, 1]) < CORR_MAX:
                    ok = False
                    break
            if ok:
                accepted.append(j)

        # Rule 7: half-Kelly sizing.
        r60 = ret[i - KELLY_N + 1:i + 1]
        for j in accepted:
            x = r60[:, j]
            if not np.all(np.isfinite(x)):
                continue
            mu = float(np.mean(x))
            var = float(np.var(x, ddof=1))
            if not np.isfinite(var) or var <= 0.0:
                continue
            kelly = max(mu / var, 0.0)
            w[j] = min(KELLY_FRACTION * kelly * score[i, j] / 3.0, MAX_W)
        total = float(w.sum())
        if total <= 0.0:
            return np.zeros(k)
        if total > 1.0:
            w = w / total

        # Rule 8: Monte Carlo ruin gate.
        chosen = w > 0.0
        mat = ret[max(1, i - MC_N + 1):i + 1][:, chosen]
        mat = mat[np.all(np.isfinite(mat), axis=1)]
        if mat.shape[0] < MC_MIN_ROWS:
            return np.zeros(k)
        w = w * _mc_scale(mat, w[chosen], MC_SEED + ordinal)
        return w
