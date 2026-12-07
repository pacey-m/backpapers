"""Hurst-filtered Bollinger mean reversion of stocks hedged against the S&P 500 (HBB).

Paper: Balemarthy, P. (2026), "Hurst-Filtered Mean Reversion in Stock-Index
Spreads: The HBB Model", Zenodo working paper. doi:10.5281/zenodo.24166559

Rules (meta.json "rules"):
1. Universe: on each daily decision date, the S&P 500 members of that date that
   have at least 121 consecutive valid closes up to and including the date. SPY
   is the hedge instrument.
2. Hedge ratio: for each eligible stock, run an OLS regression with an intercept
   of the stock's log close on SPY's log close over the last 60 sessions,
   including today. The slope is beta. Clip beta to the range [0, 3].
3. Spread: s_t = log(stock close_t) - beta * log(SPY close_t), computed for the
   last 120 sessions with today's beta.
4. Bollinger z-score: z = (s_today - mean of s over the last 20 sessions) /
   (population standard deviation of s over the last 20 sessions). Skip the
   stock if that standard deviation is zero.
5. Hurst exponent: over the last 100 sessions of s, for each lag k in
   {1, 2, 4, 8}, compute the variance of the k-session differences
   s_t - s_{t-k}. Regress log(variance) on log(k) by OLS. H = slope / 2.
6. Entry: a stock with no open position is entered long (long stock, short
   beta x stock weight of SPY) if z <= -2 and H < 0.5. It is entered short
   (short stock, long beta x stock weight of SPY) if z >= +2 and H < 0.5.
   Record the entry date, the side and the beta at entry.
7. Exit: close a long position when z >= 0 and a short position when z <= 0.
   Also close any position held for 20 sessions, and any position whose stock
   leaves the S&P 500 or has no price.
8. Sizing: each open position gets a stock-leg weight of
   1 / max(20, number of open positions), positive for longs and negative for
   shorts. The SPY weight is the sum over open positions of
   (-sign x beta at entry x stock-leg weight), netted into a single SPY position.
9. Leverage cap: if the sum of absolute stock weights plus the absolute SPY
   weight exceeds 2, scale all weights down proportionally so that it equals 2.
10. Decisions use the daily close. Trades execute at the next session's close.
    On days without entries or exits, positions are not changed except to
    re-apply the sizing and netting rules.

Implementation notes
* No state is kept between calls. The side of an open position is the sign of
  its weight in ctx.holdings. The beta at entry is recomputed from the price
  window: the 60-session OLS beta ending at the decision session just before
  ctx.entry_date (the execution session), i.e. the beta used on the entry day.
  If that window is unavailable or not finite, today's beta is used, and if
  that is not finite either, 1.0.
* Holding period: a position is closed when ctx.sessions_held >= 20.
* Exits use today's z (current 60-session beta). A held stock whose z cannot be
  computed (gaps in its window) is kept unless its price today is missing, it
  left the index, or the holding limit is reached.
* Lag variances in the Hurst step are population variances (ddof = 0). A stock
  whose lag variances are not all finite and positive has no H and is skipped.
* On days with no entry and no exit the strategy returns None (no trade): the
  number of open positions is unchanged, so sizing and netting are unchanged.
  On days with any entry or exit all open positions are re-sized and the SPY
  hedge is re-netted.
* Before 121 sessions of history exist, all weights are zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
ELIG_ROWS = 121
BETA_WIN = 60
SPREAD_WIN = 120
BOLL_WIN = 20
HURST_WIN = 100
HURST_LAGS = (1, 2, 4, 8)
BETA_MIN, BETA_MAX = 0.0, 3.0
Z_ENTRY = 2.0
H_MAX = 0.5
MAX_HOLD = 20
MIN_SLOTS = 20
GROSS_CAP = 2.0


def _betas(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    """OLS slope (with intercept) of each column of y on x, clipped to [0, 3]."""
    xm = x - x.mean()
    sxx = float(xm @ xm)
    if not np.isfinite(sxx) or sxx <= 0.0:
        return np.full(y.shape[1], np.nan)
    ym = y - y.mean(axis=0)
    return np.clip((xm @ ym) / sxx, BETA_MIN, BETA_MAX)


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "D"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if len(prices) < ELIG_ROWS or HEDGE not in prices.columns:
            return {}
        stocks = [c for c in prices.columns if c != HEDGE]
        col = {t: i for i, t in enumerate(stocks)}
        px = prices[stocks]
        logp = np.log(px.where(px > 0)).to_numpy(dtype=float)
        spy = prices[HEDGE]
        lspy = np.log(spy.where(spy > 0)).to_numpy(dtype=float)

        with np.errstate(all="ignore"):
            beta_now = _betas(logp[-BETA_WIN:], lspy[-BETA_WIN:])
            s = logp[-SPREAD_WIN:] - np.outer(lspy[-SPREAD_WIN:], beta_now)

            win = s[-BOLL_WIN:]
            mu = win.mean(axis=0)
            sd = win.std(axis=0)
            z = np.where(sd > 0, (s[-1] - mu) / np.where(sd > 0, sd, 1.0), np.nan)

            hs = s[-HURST_WIN:]
            var = np.vstack([(hs[k:] - hs[:-k]).var(axis=0) for k in HURST_LAGS])
            ok = (np.isfinite(var) & (var > 0)).all(axis=0)
            logv = np.log(np.where(np.isfinite(var) & (var > 0), var, 1.0))
            lk = np.log(np.array(HURST_LAGS, dtype=float))
            lkc = lk - lk.mean()
            slope = (lkc @ (logv - logv.mean(axis=0))) / float(lkc @ lkc)
            hurst = np.where(ok, slope / 2.0, np.nan)

        spy_ok = bool(np.isfinite(lspy[-ELIG_ROWS:]).all())
        eligible = np.isfinite(logp[-ELIG_ROWS:]).all(axis=0) & spy_ok

        # Open positions: keep, or exit.
        changed = False
        positions: dict[str, tuple[int, float]] = {}  # ticker -> (side, beta at entry)
        for t, w in ctx.holdings.items():
            if t == HEDGE or w is None or w == 0:
                continue
            side = 1 if w > 0 else -1
            i = col.get(t)
            if i is None or not np.isfinite(logp[-1, i]):
                changed = True  # left the index or no price today
                continue
            if ctx.sessions_held(t, prices) >= MAX_HOLD:
                changed = True
                continue
            zi = z[i]
            if np.isfinite(zi) and ((side > 0 and zi >= 0) or (side < 0 and zi <= 0)):
                changed = True
                continue
            positions[t] = (side, self._entry_beta(t, i, prices, logp, lspy, ctx, beta_now))

        # New entries.
        held = {t for t in ctx.holdings if t != HEDGE}
        for t in stocks:
            if t in held:
                continue
            i = col[t]
            if not eligible[i] or not np.isfinite(z[i]) or not np.isfinite(hurst[i]):
                continue
            if not np.isfinite(beta_now[i]) or hurst[i] >= H_MAX:
                continue
            if z[i] <= -Z_ENTRY:
                positions[t] = (1, float(beta_now[i]))
                changed = True
            elif z[i] >= Z_ENTRY:
                positions[t] = (-1, float(beta_now[i]))
                changed = True

        if not changed:
            return None

        n = len(positions)
        if n == 0:
            return {}
        size = 1.0 / max(MIN_SLOTS, n)
        out: dict[str, float | None] = {}
        spy_w = 0.0
        for t, (side, b) in positions.items():
            w = side * size
            out[t] = w
            spy_w -= b * w
        out[HEDGE] = spy_w
        gross = sum(abs(v) for v in out.values())
        scale = GROSS_CAP / gross if gross > GROSS_CAP else 1.0
        return {t: float(v * scale) for t, v in out.items()}

    @staticmethod
    def _entry_beta(t: str, i: int, prices: pd.DataFrame, logp: np.ndarray,
                    lspy: np.ndarray, ctx: Context, beta_now: np.ndarray) -> float:
        """Beta from the 60 sessions ending at the decision session before entry."""
        entered = ctx.entry_date.get(t)
        b = np.nan
        if entered is not None:
            pos = int(prices.index.searchsorted(entered)) - 1
            if pos >= BETA_WIN - 1:
                y = logp[pos - BETA_WIN + 1: pos + 1, i: i + 1]
                x = lspy[pos - BETA_WIN + 1: pos + 1]
                if np.isfinite(y).all() and np.isfinite(x).all():
                    with np.errstate(all="ignore"):
                        b = float(_betas(y, x)[0])
        if not np.isfinite(b):
            b = float(beta_now[i])
        if not np.isfinite(b):
            b = 1.0
        return b
