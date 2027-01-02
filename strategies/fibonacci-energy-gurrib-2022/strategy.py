"""Fibonacci retracement trading in US energy stocks.

Paper: Gurrib, I. (2022), "Technical Analysis, Energy Cryptos and Energy Equity
Markets", International Journal of Energy Economics and Policy 12(2), 249-267.
doi:10.32479/ijeep.11015

Rules (meta.json "rules"):
1. Universe: on each session, take the S&P 500 members whose SIC code is 1311,
   1381, 1382, 1389, 2911, 3533, 4922, 4923 or 5172 (our definition of energy).
   Keep the 10 with the largest market value as of the last session of the
   previous month. That value is today's market value times the month-end close
   divided by today's close (our choice).
2. Trend: for each stock and each session, fit an ordinary least-squares line to
   the last 50 daily closes, including that session, against time. The 50-day
   length is the paper's; moving the window forward every session is our choice.
   A positive slope marks an uptrend session, otherwise it is a downtrend
   session (a zero slope counts as downtrend, our choice). A trend segment is an
   unbroken run of sessions with the same direction, with no minimum length
   (our choice).
3. Swing points: in any trend segment, the swing high H and swing low L are the
   highest and lowest daily closes of the immediately preceding, completed
   segment. D = H - L. Until a preceding segment exists there are no signals.
4. Retracement levels: in an uptrend the levels are support levels, L + p x D.
   In a downtrend they are resistance levels, H - p x D. Only p = 0.236 and
   p = 0.618 generate trades.
5. Signals at the close of session t, comparing closes of t-1 and t with the
   level in force on t. Uptrend: buy one unit if close(t-1) < L + 0.236 D <
   close(t); sell one unit if close(t) < L + 0.618 D < close(t-1). Downtrend:
   buy one unit if close(t-1) < H - 0.618 D < close(t); sell one unit if
   close(t) < H - 0.236 D < close(t-1). Otherwise no signal.
6. Positions accumulate: a stock's net position n is the sum of all its buy (+1)
   and sell (-1) units since 2017-11-21, the start of the paper's sample.
   Repeated signals in the same direction add up, and n may be negative (short).
   There are no stops, targets or time exits.
7. Weights (our choice): each selected stock has weight 2% x n. If the sum of
   absolute weights exceeds 100% of NAV, scale all weights down proportionally
   to 100%. Stocks not selected have zero weight, and unused capital stays in
   cash. Trade only on sessions with a signal in a selected stock or a change in
   the selected names; otherwise leave positions unchanged.

Implementation notes
* Each stock's signals use its own non-missing adjusted closes over all history
  (expanding = True), so segments exist before 2017-11-21. n is recomputed from
  that history on every call, so no state is kept.
* The first segment only supplies H and L for the second one.
* A change in the selected names is detected from the positions: the held
  tickers differ from the selected tickers with n != 0. A swap between names
  that both have n = 0 therefore does not trade.
* Stocks without a market value or a month-end close are not eligible; if fewer
  than 10 are eligible, all of them are used. Ties are broken by ticker.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIC_CODES = [1311, 1381, 1382, 1389, 2911, 3533, 4922, 4923, 5172]
TOP_N = 10
TREND_DAYS = 50
BUY_UP = 0.236       # uptrend: buy when the close rises through L + p x D
SELL_UP = 0.618      # uptrend: sell when the close falls through L + p x D
BUY_DOWN = 0.618     # downtrend: buy when the close rises through H - p x D
SELL_DOWN = 0.236    # downtrend: sell when the close falls through H - p x D
COUNT_FROM = pd.Timestamp("2017-11-21")
UNIT_WEIGHT = 0.02
MAX_GROSS = 1.0
# Centred time index: its dot product with a window has the sign of the OLS slope.
TIME = np.arange(TREND_DAYS) - (TREND_DAYS - 1) / 2.0


def _select(prices: pd.DataFrame, ctx: Context) -> list[str]:
    """The largest energy members by market value at the previous month-end."""
    earlier = prices.loc[prices.index < ctx.date.to_period("M").start_time]
    if earlier.empty:
        return []
    industry = pd.to_numeric(ctx.accounts.industry.reindex(prices.columns), errors="coerce")
    market_cap = ctx.accounts.market_cap.reindex(prices.columns)
    value = market_cap * earlier.iloc[-1] / prices.iloc[-1]
    value = value[industry.isin(SIC_CODES)]
    value = value[np.isfinite(value) & (value > 0.0)]
    ranked = value.sort_index().sort_values(ascending=False, kind="mergesort")
    return list(ranked.index[:TOP_N])


def _units(closes: pd.Series) -> tuple[int, int]:
    """Net units since COUNT_FROM and the signal (+1, -1 or 0) on the last session."""
    y = closes.to_numpy(dtype=float)
    if len(y) <= TREND_DAYS:
        return 0, 0
    up = np.correlate(y, TIME, mode="valid") > 0.0   # element i is session i + TREND_DAYS - 1
    new_segment = np.r_[True, up[1:] != up[:-1]]
    starts = np.flatnonzero(new_segment)
    segment = np.cumsum(new_segment) - 1
    trend_closes = y[TREND_DAYS - 1:]
    highs = np.maximum.reduceat(trend_closes, starts)
    lows = np.minimum.reduceat(trend_closes, starts)

    valid = np.flatnonzero(segment > 0)              # sessions with a preceding segment
    if valid.size == 0:
        return 0, 0
    t = valid + TREND_DAYS - 1
    high = highs[segment[valid] - 1]
    low = lows[segment[valid] - 1]
    span = high - low
    rising = up[valid]
    buy_level = np.where(rising, low + BUY_UP * span, high - BUY_DOWN * span)
    sell_level = np.where(rising, low + SELL_UP * span, high - SELL_DOWN * span)
    before, now = y[t - 1], y[t]
    buys = (before < buy_level) & (buy_level < now)
    sells = (now < sell_level) & (sell_level < before)
    signal = buys.astype(int) - sells.astype(int)
    counted = closes.index[t] >= COUNT_FROM
    return int(signal[counted].sum()), int(signal[-1])


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "D"
    lookback = 260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        selected = _select(prices, ctx)
        targets: dict[str, float] = {}
        signalled = False
        for ticker in selected:
            units, today = _units(prices[ticker].dropna())
            signalled = signalled or today != 0
            if units != 0:
                targets[ticker] = UNIT_WEIGHT * units

        if not signalled and set(ctx.holdings) == set(targets):
            return None

        gross = sum(abs(w) for w in targets.values())
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0
        return {ticker: float(w * scale) for ticker, w in targets.items()}
