"""Volume Propulsion: beta-adjusted candle-volume thrust on 15-minute bars.

Paper: Khoong, W. H. (2026), "Novel Physics-Inspired Trading Signals from OHLCV
Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume
Propulsion", arXiv:2612.08094. https://arxiv.org/abs/2612.08094

Rules (meta.json "rules"):
1. Use 15-minute regular-session bars (open, high, low, close, volume) for AAPL,
   AMZN, META, NFLX, NVDA, NVDL, TSLA, TSLL and SPY. Decide at the end of every
   bar (09:45, 10:00, and so on to 15:45, and the close). Orders, both entries
   and exits, fill just after the decision; a decision at the close fills at the
   next open. Bars are counted continuously across days.
2. Each of the eight traded tickers (all except SPY) has its own slice of one
   eighth of NAV (equal slices, our choice) and is long or flat independently of
   the others. A long position uses the whole slice (position fraction 1.0).
   There are no short positions, and unused slices stay in cash. SPY always has
   weight 0.
3. For each traded ticker and bar t, candle location
   b = (close - open) / (high - low), clipped to [-1, 1]. Relative volume
   v = volume of bar t / median volume of the previous N = 20 bars (t-20 to t-1).
   Thrust q = b * ln(1 + min(v, 5)). The value is invalid if high equals low or
   the median volume is zero.
4. F = mean of q over the last 20 bars including bar t, divided by the sample
   standard deviation of q over the same 20 bars. F is undefined if any of the
   20 values is invalid or the deviation is zero (window including bar t and
   sample deviation: our choice).
5. With r = ln(close / previous bar's close) for the ticker and for SPY,
   estimate beta from up to the last 3N = 60 paired returns ending at bar t-1,
   requiring at least 2N = 40 pairs: sample covariance of ticker and SPY returns
   divided by sample variance of SPY returns, clipped to [-2, 3].
6. Market drift W = sum of SPY's last 20 log returns including bar t, divided by
   (sample standard deviation of SPY's 20 log returns from t-20 to t-1, times
   sqrt(20)). The net score is G = F - beta * W.
7. Entry: when a ticker is flat, go long if G >= 0.75 (g_in), F > 0 and its
   close is above the previous bar's close.
8. Exit: when long, go flat if G <= 0 (g_out), or if the ticker's close is not
   above the previous bar's close (flat or down bar).
9. Maximum hold: also go flat once the position has been held for 60 bars
   (counted from the entry fill; counting convention our choice). The ticker may
   be bought again on a later bar if the entry conditions hold.
10. Stop loss: also go flat if the latest completed bar's close is 10% or more
    below the entry price.
    If F, beta, W or G is undefined, open no new position and keep an existing
    one unless the flat-or-down-bar exit, the maximum hold or the stop applies.
    (In meta.json the last sentence is its own, eleventh rule.)

Implementation notes
* Bar t is the last row of ``prices``. The first bar of a day is compared with
  the previous day's last close, so its return includes the overnight gap.
* Beta uses the 60 bars t-60 to t-1; pairs with a missing return are dropped.
* The holding period is the number of bars ending after the entry fill
  (``ctx.sessions_held``); the position is closed when it reaches 60.
* The stop is checked on 15-minute bar closes only (a close-based stop).
* Exits apply to held tickers and entries to flat ones, so a ticker is never
  re-entered on the bar that closes it.
* ``None`` is returned when no ticker changes state. When one does, the other
  held tickers keep their current positions (value ``None``).
* Missing bars (for example NVDL and TSLL before they launched) leave the
  features undefined.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
TRADED = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "NVDL", "TSLA", "TSLL"]
SLICE = 1.0 / 8.0

N = 20
MAX_REL_VOLUME = 5.0
BETA_WINDOW = 3 * N
BETA_MIN_PAIRS = 2 * N
BETA_LOW = -2.0
BETA_HIGH = 3.0
G_IN = 0.75
G_OUT = 0.0
MAX_HOLD_BARS = 60
STOP_LOSS = 0.10

# Every 15 minutes from 09:45 to 15:45, then the session's close.
TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(9 * 60 + 45, 15 * 60 + 46, 15)]


def thrust_score(open_: pd.Series, high: pd.Series, low: pd.Series,
                 close: pd.Series, volume: pd.Series) -> float:
    """F: mean / sample deviation of the last N thrust values (NaN if undefined)."""
    spread = (high - low).where(high > low)
    location = ((close - open_) / spread).clip(-1.0, 1.0)
    median = volume.rolling(N).median().shift(1)
    rel_volume = volume / median.where(median > 0.0)
    q = location * np.log1p(rel_volume.clip(upper=MAX_REL_VOLUME))
    window = q.iloc[-N:]
    if window.count() < N or window.max() == window.min():
        return math.nan
    return float(window.mean() / window.std())


def beta_estimate(ret: pd.Series, market_ret: pd.Series) -> float:
    """Beta from the paired returns of the bars t-60 to t-1 (NaN if undefined)."""
    y = ret.iloc[-(BETA_WINDOW + 1):-1]
    x = market_ret.iloc[-(BETA_WINDOW + 1):-1]
    valid = x.notna() & y.notna()
    if int(valid.sum()) < BETA_MIN_PAIRS:
        return math.nan
    x = x[valid]
    y = y[valid]
    variance = float(x.var())
    if not variance > 0.0:
        return math.nan
    beta = float(y.cov(x)) / variance
    return min(max(beta, BETA_LOW), BETA_HIGH)


def market_drift(market_ret: pd.Series) -> float:
    """W: SPY's N-bar return in units of its prior volatility (NaN if undefined)."""
    recent = market_ret.iloc[-N:]
    prior = market_ret.iloc[-(N + 1):-1]
    if recent.count() < N or prior.count() < N:
        return math.nan
    deviation = float(prior.std())
    if not deviation > 0.0:
        return math.nan
    return float(recent.sum()) / (deviation * math.sqrt(N))


class Strategy(BaseStrategy):
    universe = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "NVDL", "TSLA", "TSLL", "SPY"]
    rebalance = "I"
    decision_times = TIMES
    bar = "15Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if len(prices) < 2:
            return None

        opens = prices["open"]
        highs = prices["high"]
        lows = prices["low"]
        closes = prices["close"]
        volumes = prices["volume"]

        market_ret = np.log(closes[MARKET]).diff()
        drift = market_drift(market_ret)

        # Held positions are kept untouched unless an exit fires.
        targets: dict[str, float | None] = {t: None for t in TRADED if t in ctx.holdings}
        changed = False

        for ticker in TRADED:
            close = closes[ticker]
            last = float(close.iloc[-1])
            previous = float(close.iloc[-2])
            f_score = thrust_score(opens[ticker], highs[ticker], lows[ticker],
                                   close, volumes[ticker])
            beta = beta_estimate(np.log(close).diff(), market_ret)
            g_score = f_score - beta * drift

            # Comparisons with NaN are False: undefined values trigger nothing.
            if ticker in ctx.holdings:
                entry = ctx.entry_price.get(ticker)
                stopped = entry is not None and last <= entry * (1.0 - STOP_LOSS)
                expired = ctx.sessions_held(ticker, prices) >= MAX_HOLD_BARS
                if g_score <= G_OUT or last <= previous or expired or stopped:
                    targets[ticker] = 0.0
                    changed = True
            elif g_score >= G_IN and f_score > 0.0 and last > previous:
                targets[ticker] = SLICE
                changed = True

        return targets if changed else None
