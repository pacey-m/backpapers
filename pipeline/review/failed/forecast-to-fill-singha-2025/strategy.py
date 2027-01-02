"""Forecast-to-Fill trend and momentum timing of gold futures.

Paper: Singha, M., Aguilera-Toste, J. and Lahiri, V. (2025), "Forecast-to-Fill:
Benchmark-Neutral Alpha and Billion-Dollar Capacity in Gold Futures (2015-2025)",
arXiv:2511.08571. https://arxiv.org/abs/2511.08571

Rules (meta.json "rules"):
1. Trade only CME gold futures (GC=F, front contract, back-adjusted), long or
   flat. Decide after every daily close; orders fill at the next session's close.
2. Walk-forward, advanced monthly: at the first session of each calendar month,
   re-estimate the training statistics (slope mean and standard deviation,
   initial variance, Kelly moments) on the daily observations of the previous 10
   years (120 calendar months), ending at the last close before that month. Use
   this latest estimate for every decision in the month. Hold cash until a full
   10-year window exists.
3. Slope: y is the log close and ey its exponential moving average,
   ey(t) = L*ey(t-1) + (1-L)*y(t), L = 19/21, started at the first available
   close. d(t) = ey(t) - ey(t-1), z(t) = (d(t) - training mean of d) / training
   standard deviation of d.
4. Regime score: p_trend = (z clipped to [-3, 3] + 3) / 6. Momentum m = 1 if
   today's close is above the close 50 sessions earlier, else 0.
   p_bull = 0.6*p_trend + 0.4*m, p_bear = 1 - p_bull.
5. Entry: when flat, open a long if p_bull >= 0.52 and d(t) > 0. After an exit, a
   new entry is possible from the following session if the condition holds again.
6. Exits, checked on daily closes while long, each closing the whole position:
   (a) close < entry price - 2*ATR14; (b) close < highest close since entry -
   1.5*ATR14; (c) the position has been open for 30 trading days;
   (d) p_bear > 0.5. ATR14 is the simple 14-day average, as of today, of the true
   range max(high - low, |high - previous close|, |low - previous close|).
7. Volatility budget: v(t+1) = T*v(t) + (1-T)*r(t)^2, r the simple daily return,
   T = 19/21, v started at the training-window variance of r.
   w_vol = min(2.0, (0.15/sqrt(252)) / sqrt(v(t+1))).
8. Confidence scaling: w_conf = w_vol * max(0, (p_bull - 0.5) / 0.5).
9. Kelly multiplier, re-estimated each month: on the training window s(t) = 1 if
   p_bull(t) >= 0.52 and d(t) > 0, else 0, and R(t) = s(t-2)*r(t). With mu and
   sig2 the mean and variance of R, k = 0.00007 and g = 0.02: if mu > k then
   x = (-3g + sqrt(9g^2 + 16*sig2*(mu - k))) / (4*sig2) and f = x^2, else f = 0.
   K = 0.4*f, and if K is below 0.25 (including zero) K = 0.25.
10. Target weight while a position is open or being opened:
    min(2.0, K * w_conf), recomputed every session. Otherwise 0 (cash).

Implementation notes
* Stops are close-based: they are checked on daily closes only and fill at the
  next session's close.
* The training window is the 120 calendar months before the decision month. It
  counts as full if the price history starts within its first 14 days.
* All statistics are recomputed from the decision date on every call, so they are
  the same for every session of a month.
* The variance recursion starts on the first day of the current training window.
  Standard deviations and variances are sample estimates (ddof = 1).
* s(t) is 0 on days without 50 earlier sessions for momentum.
* Price levels are back-adjusted and may change between calls, so the entry price
  is the close on the entry date in the current history (the fill close), and the
  highest close runs from that date to today.
* The 30-day limit fires when 30 sessions have passed since the entry session.
* On an exit day the weight is 0; there is no re-entry on the same decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GC=F"
TRAIN_MONTHS = 120
START_GRACE_DAYS = 14
EMA_ALPHA = 2.0 / 21.0          # 1 - L, with L = 19/21
MOMENTUM_SESSIONS = 50
Z_CLIP = 3.0
TREND_BLEND = 0.6
MOMENTUM_BLEND = 0.4
ENTRY_THRESHOLD = 0.52
ATR_SESSIONS = 14
STOP_ATR = 2.0
TRAIL_ATR = 1.5
MAX_HOLD_SESSIONS = 30
VOL_ALPHA = 2.0 / 21.0          # 1 - T, with T = 19/21
TARGET_VOL = 0.15
SESSIONS_PER_YEAR = 252
MAX_WEIGHT = 2.0
KELLY_LAG = 2
KELLY_COST = 0.00007
KELLY_G = 0.02
KELLY_FRACTION = 0.4
KELLY_FLOOR = 0.25


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 2500
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {TICKER: 0.0}
        close = prices[TICKER].dropna()

        month_start = pd.Timestamp(year=ctx.date.year, month=ctx.date.month, day=1)
        window_start = month_start - pd.DateOffset(months=TRAIN_MONTHS)
        if close.empty or close.index[0] > window_start + pd.Timedelta(days=START_GRACE_DAYS):
            return cash
        train = (close.index >= window_start) & (close.index < month_start)

        # Slope and regime score over the whole history, with this month's statistics.
        slope = np.log(close).ewm(alpha=EMA_ALPHA, adjust=False).mean().diff()
        slope_mean = float(slope[train].mean())
        slope_std = float(slope[train].std())
        if not slope_std > 0.0:
            return cash
        z = (slope - slope_mean) / slope_std
        p_trend = (z.clip(-Z_CLIP, Z_CLIP) + Z_CLIP) / (2.0 * Z_CLIP)
        earlier = close.shift(MOMENTUM_SESSIONS)
        momentum = (close > earlier).astype(float)
        p_bull = TREND_BLEND * p_trend + MOMENTUM_BLEND * momentum
        p_now = float(p_bull.iloc[-1])
        slope_now = float(slope.iloc[-1])

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if held:
            if 1.0 - p_now > 0.5 or self._stopped(close, ctx):
                return cash
        elif not (p_now >= ENTRY_THRESHOLD and slope_now > 0.0):
            return cash

        returns = close.pct_change()

        # Volatility budget: EWMA variance started at the training-window variance.
        start_var = float(returns[train].var())
        squared = returns[returns.index >= window_start].dropna().to_numpy() ** 2
        recursion = pd.Series(np.concatenate(([start_var], squared)))
        next_var = float(recursion.ewm(alpha=VOL_ALPHA, adjust=False).mean().iloc[-1])
        daily_target = TARGET_VOL / math.sqrt(SESSIONS_PER_YEAR)
        w_vol = min(MAX_WEIGHT, daily_target / math.sqrt(next_var)) if next_var > 0.0 else MAX_WEIGHT
        w_conf = w_vol * max(0.0, (p_now - 0.5) / 0.5)

        # Kelly multiplier from the training window.
        signal = ((p_bull >= ENTRY_THRESHOLD) & (slope > 0.0) & earlier.notna()).astype(float)
        strategy_returns = (signal.shift(KELLY_LAG, fill_value=0.0) * returns)[train].dropna()
        kelly = self._kelly(float(strategy_returns.mean()), float(strategy_returns.var()))

        weight = min(MAX_WEIGHT, kelly * w_conf)
        return {TICKER: float(weight) if math.isfinite(weight) else 0.0}

    def _stopped(self, close: pd.Series, ctx: Context) -> bool:
        """True if the ATR stop, the trailing stop or the time limit fires."""
        entered = ctx.entry_date.get(TICKER)
        if entered is None:
            return False
        since_entry = close[close.index >= entered]
        if since_entry.empty:
            return False
        if int((close.index > entered).sum()) >= MAX_HOLD_SESSIONS:
            return True

        high = ctx.bars["high"][TICKER].reindex(close.index)
        low = ctx.bars["low"][TICKER].reindex(close.index)
        previous = close.shift(1)
        true_range = pd.concat(
            [high - low, (high - previous).abs(), (low - previous).abs()], axis=1
        ).max(axis=1)
        atr = float(true_range.iloc[-ATR_SESSIONS:].mean())

        last = float(close.iloc[-1])
        entry_price = float(since_entry.iloc[0])
        highest = float(since_entry.max())
        return last < entry_price - STOP_ATR * atr or last < highest - TRAIL_ATR * atr

    def _kelly(self, mu: float, sig2: float) -> float:
        """Fractional Kelly multiplier with a floor."""
        f = 0.0
        if mu > KELLY_COST and sig2 > 0.0:
            root = math.sqrt(9.0 * KELLY_G ** 2 + 16.0 * sig2 * (mu - KELLY_COST))
            x = (-3.0 * KELLY_G + root) / (4.0 * sig2)
            f = x ** 2
        return max(KELLY_FLOOR, KELLY_FRACTION * f)
