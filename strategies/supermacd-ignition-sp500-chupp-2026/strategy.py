"""SuperMACD histogram ignition on S&P 500 stocks.

Paper: Chupp, R. (2026), "SuperMACD: Eliminating Oscillator Whipsaws via
Continuous Multi-Horizon Histogram Ignition", SSRN. doi:10.2139/ssrn.7798579

Rules (meta.json "rules"):
1. Each session, after the close, compute the signal for every stock that is an
   S&P 500 member on that date, using daily adjusted closes up to that date. A
   stock is eligible only if it has a close on that date and at least 150 closes
   in the price window.
2. For each stock build five MACD engines with (fast, slow, signal) spans
   (4,10,4), (8,18,6), (12,26,9), (16,36,12) and (24,52,16). Every EMA is
   recursive with alpha = 2/(span+1), seeded with its first available value. The
   MACD line is the fast EMA of the close minus the slow EMA, the signal line is
   the EMA of the MACD line, and the histogram is MACD line minus signal line.
3. Divide each histogram by a 14-session ATR to get h. ATR is Wilder's
   smoothing (alpha = 1/14) of the absolute close-to-close price change. If ATR
   is zero, h is zero.
4. For each engine k compute the velocity d_k = h_k on the session minus h_k on
   the previous session, and take the signs (+1, 0 or -1) of h_k and of d_k.
5. The ignition score is I = sum over k of
   w_k * (0.40 * sign(h_k) + 0.60 * sign(d_k)), with
   w = (0.15, 0.20, 0.30, 0.20, 0.15) for engines 1 to 5.
6. A long trigger occurs when I >= 0.70 and d_1, d_2 and d_3 are all positive.
   A short trigger occurs when I <= -0.70 and d_1, d_2 and d_3 are all negative.
7. Each stock has a state of +1, -1 or 0, updated session by session in this
   order: a long trigger sets +1; otherwise a short trigger sets -1; otherwise a
   +1 state returns to 0 if I < 0.15, and a -1 state returns to 0 if I > -0.15;
   otherwise the state is unchanged. The initial state is 0.
8. Every stock with a non-zero state gets the same absolute weight, 1 divided by
   the number of eligible stocks with a non-zero state, signed by its state, so
   gross exposure is 100% of NAV. Weights are reset each session. If no stock is
   active, hold no position.

Implementation notes
* lookback = 300 sessions (the rules do not fix the window length). The averages
  are seeded, and the state machine starts at 0, at the start of this window on
  every call, so no memory is kept between calls.
* Each stock is computed on its non-missing closes only: they are moved, in
  order, to the bottom of the array, leaving only leading NaNs.
* The first ATR value is the first absolute change. Rows without a defined
  score leave the state unchanged.
* Score thresholds use a tolerance of 1e-9; velocities with |d| < 1e-12 count
  as zero.
* Stocks not named in the returned weights (inactive, ineligible or no longer in
  the index) get weight 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_CLOSES = 150
ENGINES = ((4, 10, 4), (8, 18, 6), (12, 26, 9), (16, 36, 12), (24, 52, 16))
ENGINE_WEIGHTS = (0.15, 0.20, 0.30, 0.20, 0.15)
TRIGGER_ENGINES = 3
ATR_PERIOD = 14
LEVEL_PART = 0.40
VELOCITY_PART = 0.60
ENTRY_SCORE = 0.70
EXIT_SCORE = 0.15
SCORE_TOL = 1e-9
VELOCITY_TOL = 1e-12
GROSS = 1.0


def _ema(frame: pd.DataFrame, span: int) -> pd.DataFrame:
    return frame.ewm(alpha=2.0 / (span + 1.0), adjust=False).mean()


def _states(closes: np.ndarray) -> np.ndarray:
    """State (+1, -1, 0) of each column at the last row; NaNs only lead."""
    close = pd.DataFrame(closes)
    atr = close.diff().abs().ewm(alpha=1.0 / ATR_PERIOD, adjust=False).mean()

    score = np.zeros(closes.shape)
    rising = np.ones(closes.shape, dtype=bool)
    falling = np.ones(closes.shape, dtype=bool)
    for k, ((fast, slow, signal), weight) in enumerate(zip(ENGINES, ENGINE_WEIGHTS)):
        macd = _ema(close, fast) - _ema(close, slow)
        histogram = macd - _ema(macd, signal)
        h = (histogram / atr).mask(atr == 0.0, 0.0).to_numpy()
        d = np.full(h.shape, np.nan)
        d[1:] = h[1:] - h[:-1]
        sign_d = np.where(np.abs(d) < VELOCITY_TOL, 0.0, np.sign(d))
        score = score + weight * (LEVEL_PART * np.sign(h) + VELOCITY_PART * sign_d)
        if k < TRIGGER_ENGINES:
            rising &= sign_d > 0.0
            falling &= sign_d < 0.0

    long_trigger = (score >= ENTRY_SCORE - SCORE_TOL) & rising
    short_trigger = (score <= -ENTRY_SCORE + SCORE_TOL) & falling
    long_fade = score < EXIT_SCORE - SCORE_TOL
    short_fade = score > -EXIT_SCORE + SCORE_TOL

    state = np.zeros(closes.shape[1])
    for t in range(closes.shape[0]):
        exits = ((state == 1.0) & long_fade[t]) | ((state == -1.0) & short_fade[t])
        state = np.where(
            long_trigger[t],
            1.0,
            np.where(short_trigger[t], -1.0, np.where(exits, 0.0, state)),
        )
    return state


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        values = prices.to_numpy(dtype=float)
        valid = ~np.isnan(values)
        eligible = valid[-1] & (valid.sum(axis=0) >= MIN_CLOSES)
        if not eligible.any():
            return {}

        columns = prices.columns[eligible]
        values = values[:, eligible]
        # Stable sort on validity: missing rows go first, closes keep their order.
        order = np.argsort(valid[:, eligible], axis=0, kind="stable")
        state = _states(np.take_along_axis(values, order, axis=0))

        active = int(np.count_nonzero(state))
        if active == 0:
            return {}
        size = GROSS / active
        return {
            ticker: float(size * side)
            for ticker, side in zip(columns, state)
            if side != 0.0
        }
