"""Oscillator Well: volatility-scaled dip rebound on 15-minute bars.

Paper: Khoong, W. H. (2026), "Novel Physics-Inspired Trading Signals from OHLCV
Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume
Propulsion", arXiv:2612.08094. https://arxiv.org/abs/2612.08094

Rules (meta.json "rules"):
1. Universe: AAPL, AMZN, META, NFLX, NVDA, NVDL, TSLA and TSLL. Each is an
   independent long-or-flat strategy with its own slice of one eighth of NAV
   (equal slices are our choice). A slice stays in cash while its instrument
   does not yet have enough price history.
2. Bars are 15-minute regular-session bars, joined across days into one series
   (the 15-minute interval is our choice among the paper's four). Decide at the
   completion of every bar (09:45, 10:00, and so on up to 15:45 and the close);
   orders fill right after the decision, and a decision at the close fills at
   the next day's open.
3. With x = log of the bar close, r = the change in x from the previous bar and
   N = 40: mu_t is the mean of x over the N bars t-N to t-1; sigma_t is the
   sample standard deviation of the N returns r from t-N to t-1 (sample version
   is our choice); z_t = (x_t - mu_t) / (sigma_t * sqrt(N)); nu_t = z_t -
   z_(t-1), where z_(t-1) is computed the same way one bar earlier. If sigma is
   zero or data are missing, there is no new entry.
4. Entry: a flat instrument is bought when z_t <= -1.5, nu_t > 0 and the bar's
   close is above the previous bar's close.
5. Signal exit: a held instrument is sold when z_t >= -0.25, or when the bar's
   close is flat or below the previous bar's close.
6. Time exit: a held instrument is sold after at most 3N = 120 bars.
7. Stop loss: a held instrument is also sold when the completed bar's close is
   10% or more below its entry price.
8. A held position takes the full slice (position fraction 1.0) and is otherwise
   left unchanged; flat slices stay in cash. There are no short positions or
   borrowing, and an instrument is not re-bought on the same bar that triggers
   its exit (our choice). The rule is expected to be out of the market the great
   majority of the time.

Implementation notes
* z_t uses N+2 closes (the N returns before t need N+1 closes, plus x_t), so
  z_t and z_(t-1) together need N+3 closes. Any missing close among those an
  estimate uses makes it NaN, which blocks a new entry.
* If the latest close is missing, the instrument's position is left unchanged.
* Holding time is counted in 15-minute bars since entry; the position is sold at
  the decision where 120 bars have elapsed.
* The stop is a close-based stop on completed 15-minute bars, measured from the
  engine's entry price.
* Only entries and exits are traded. Every other instrument is returned as None
  (keep), so held positions drift and are not rebalanced to one eighth.
* No borrowing: if positions that drifted up leave less cash than the new
  entries need, the entries share the remaining cash equally.
* On early-close days only the bars that exist are used.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "NVDL", "TSLA", "TSLL"]
SLICE = 1.0 / 8.0
N = 40
Z_IN = 1.5
Z_OUT = 0.25
MAX_HOLD_BARS = 3 * N
STOP_LOSS = 0.10
# Every 15 minutes from 09:45 to 15:45 (minutes after midnight), then the close.
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(585, 946, 15)] + ["close"]


def _z_score(closes: np.ndarray) -> float:
    """z of the last close against the N bars before it; NaN if it cannot be computed."""
    if len(closes) != N + 2 or not np.all(np.isfinite(closes)) or np.any(closes <= 0.0):
        return math.nan
    x = np.log(closes)
    past = x[:-1]  # bars t-N-1 .. t-1
    mu = float(past[1:].mean())  # x over t-N .. t-1
    sigma = float(np.diff(past).std(ddof=1))  # returns over t-N .. t-1
    if not sigma > 0.0:
        return math.nan
    return (float(x[-1]) - mu) / (sigma * math.sqrt(N))


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["close"]
    lookback = 160  # covers the N+3 closes of the signal and the 120-bar time exit

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        entries: list[str] = []
        exits: list[str] = []
        kept_weight = 0.0

        for ticker in self.universe:
            closes = prices[ticker].to_numpy(dtype=float)
            held_weight = float(ctx.holdings.get(ticker, 0.0))
            held = held_weight > 0.0

            if len(closes) < 2 or not math.isfinite(closes[-1]):
                kept_weight += held_weight
                continue

            close = float(closes[-1])
            previous = float(closes[-2])
            z_now = _z_score(closes[-(N + 2):])

            if held:
                entry_price = ctx.entry_price.get(ticker)
                signal_exit = z_now >= -Z_OUT or close <= previous
                time_exit = ctx.sessions_held(ticker, prices) >= MAX_HOLD_BARS
                stop_exit = entry_price is not None and close / entry_price - 1.0 <= -STOP_LOSS
                if signal_exit or time_exit or stop_exit:
                    exits.append(ticker)
                else:
                    kept_weight += held_weight
            else:
                z_previous = _z_score(closes[-(N + 3):-1])
                velocity = z_now - z_previous  # NaN if either is missing
                if z_now <= -Z_IN and velocity > 0.0 and close > previous:
                    entries.append(ticker)

        if not entries and not exits:
            return None

        target: dict[str, float | None] = {t: None for t in self.universe}
        for ticker in exits:
            target[ticker] = 0.0
        if entries:
            cash = max(1.0 - kept_weight, 0.0)
            size = min(SLICE, cash / len(entries))
            for ticker in entries:
                target[ticker] = float(size)
        return target
