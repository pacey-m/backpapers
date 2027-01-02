"""Fractal adaptive moving average (FRAMA) crossover on EUR/USD (Euro FX future).

Paper: Gurrib, I. and Elshareif, E. E. (2016), "Optimizing the Performance of the
Fractal Adaptive Moving Average Strategy: The Case of EUR/USD", International
Journal of Economics and Finance 8(2). doi:10.5539/ijef.v8n2p171

Rules (meta.json "rules"):
1. Trade the front Euro FX future (6E=F), long or short EUR against USD, using its
   daily high, low and close (back-adjusted series). The signal is evaluated at
   every daily close.
2. Each day take the last N = 131 sessions, including today, and split them into
   an older part of 65 sessions and a recent part of 66 sessions (our choice,
   since N is odd). HL1 = (highest high - lowest low of the older part) / 65,
   HL2 = the same for the recent part / 66, HL12 = (highest high - lowest low of
   all 131 sessions) / 131. Fractal dimension
   D = (ln(HL1 + HL2) - ln(HL12)) / ln(2).
3. Smoothing factor alpha = exp(-4.6 * (D - 1)), limited to the range 0.01 to 1
   (our choice of clipping, matching the stated slowest and fastest averages).
4. FRAMA_t = FRAMA_(t-1) + alpha_t * (Close_t - FRAMA_(t-1)). The recursion starts
   at the first session with 131 sessions of history, with FRAMA set to that day's
   close, and runs forward over all later sessions.
5. Buy signal: today's close is above today's FRAMA and yesterday's close was below
   yesterday's FRAMA. The target weight becomes +1.0 (long notional of 100% of NAV).
6. Sell signal: today's close is below today's FRAMA and yesterday's close was
   above yesterday's FRAMA. The target weight becomes -1.0 (short notional of 100%
   of NAV).
7. On days with neither signal, keep the side of the most recent signal. Hold no
   position only if no signal has occurred yet in the available history.

Implementation notes
* expanding = True: the FRAMA path and the latest signal are recomputed on every
  decision date from the start of the available history. No state is kept.
* Only sessions with high, low and close all present are used.
* If HL12 or HL1 + HL2 is zero or not finite, the previous alpha is carried (0.01
  if there is none).
* Comparisons are strict: equality on either day gives no new signal.
* A trade is sent only when the side held differs from the side of the most recent
  signal. Otherwise weights() returns None, so the position is kept without daily
  rebalancing. This also opens the position on the first decision of the backtest.
* Prices are back-adjusted, so they are used only for ranges and the crossover.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "6E=F"
WINDOW = 131
OLDER = 65
RECENT = WINDOW - OLDER
DECAY = 4.6
MIN_ALPHA = 0.01
MAX_ALPHA = 1.0


def _alphas(high: pd.Series, low: pd.Series) -> np.ndarray:
    """Smoothing factor for every session from the first one with a full window."""
    older_range = (high.rolling(OLDER).max() - low.rolling(OLDER).min()).shift(RECENT)
    recent_range = high.rolling(RECENT).max() - low.rolling(RECENT).min()
    full_range = high.rolling(WINDOW).max() - low.rolling(WINDOW).min()

    parts = (older_range / OLDER + recent_range / RECENT).to_numpy()[WINDOW - 1:]
    whole = (full_range / WINDOW).to_numpy()[WINDOW - 1:]
    valid = np.isfinite(parts) & np.isfinite(whole) & (parts > 0.0) & (whole > 0.0)

    alpha = np.full(len(parts), np.nan)
    dimension = (np.log(parts[valid]) - np.log(whole[valid])) / np.log(2.0)
    alpha[valid] = np.clip(np.exp(-DECAY * (dimension - 1.0)), MIN_ALPHA, MAX_ALPHA)
    return pd.Series(alpha).ffill().fillna(MIN_ALPHA).to_numpy()


def _latest_side(close: np.ndarray, alpha: np.ndarray) -> int:
    """Run FRAMA forward and return the side of the most recent signal (0 if none)."""
    side = 0
    prev_close = float(close[0])
    frama = prev_close
    for price, a in zip(close[1:].tolist(), alpha[1:].tolist()):
        prev_frama = frama
        frama = prev_frama + a * (price - prev_frama)
        if price > frama and prev_close < prev_frama:
            side = 1
        elif price < frama and prev_close > prev_frama:
            side = -1
        prev_close = price
    return side


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = WINDOW
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        data = pd.DataFrame(
            {
                "high": ctx.bars["high"][TICKER],
                "low": ctx.bars["low"][TICKER],
                "close": prices[TICKER],
            }
        ).dropna()

        side = 0
        if len(data) >= WINDOW:
            alpha = _alphas(data["high"], data["low"])
            close = data["close"].to_numpy()[WINDOW - 1:]
            side = _latest_side(close, alpha)

        held = ctx.holdings.get(TICKER, 0.0)
        held_side = int(held > 0.0) - int(held < 0.0)
        if held_side == side:
            return None
        return {TICKER: float(side)}
