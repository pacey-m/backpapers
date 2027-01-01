"""Bitcoin-versus-coin pairs trading.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean
Reversion Fails to Pay What Investors Capture after Execution and Costs",
arXiv:2612.49486.

Rules (meta.json "rules"):
1. There are nine pairs, each of Bitcoin (first asset) and one of ETH, XRP, BCH,
   ADA, LTC, XEM, XLM, NEO and DASH (second asset). The choice of these nine as
   large other coins of January 2018 is our reconstruction. Every calendar day is
   a session and each pair is handled on its own.
2. Hedge: for a signal day in calendar year Y, h is the slope of an ordinary
   least-squares regression (with intercept, our choice) of the coin's daily
   simple returns on Bitcoin's daily simple returns over the two preceding
   calendar years Y-2 and Y-1, using those of these returns that lie inside the
   available history window. A pair may give a new signal only if its coin's
   daily history covers both preceding years in full. Coin histories begin in
   November 2017, so no signal day is before 1 January 2020. A pair also gives no
   signal if fewer than 300 such returns are visible or if h is not positive (our
   choice).
3. Gap and score: on day t, g_t = (h*ln(P_BTC,t) - ln(P_coin,t)) / (1+h) from
   daily closes. The score is z_t = (g_t - mean) / standard deviation, where mean
   and sample standard deviation (our choice) are taken over the 60 days before
   t, excluding t, with the same h for all of them.
4. Entry, only for a pair with no open position: if z_t > 2, buy the coin and
   short Bitcoin; if z_t < -2, buy Bitcoin and short the coin. The trade is
   placed at the next day's close. Within the pair, a fraction h/(1+h) of its
   capital is in Bitcoin and 1/(1+h) in the coin, on opposite sides.
5. Exit: for an open pair, compute the score each day as above but with the h of
   its signal day's year. If fewer than 90 returns of that h's two years are
   still visible, use the current year's h instead (our choice). A position
   opened on z > 2 gets an exit signal on the first day with z <= 0, one opened
   on z < -2 on the first day with z >= 0. It is closed at the next day's close.
   There is no stop-loss, time limit or year-end close.
6. Capital: each of the nine pairs has a fixed slice of 1/9 of NAV, used in full
   while the pair is open (coin leg 1/(9(1+h)), Bitcoin leg h/(9(1+h))). The
   Bitcoin target is the sum of the Bitcoin legs of all open pairs. Slices of
   closed pairs stay in cash. On days with no new entry or exit signal in any
   pair, positions are left unchanged (our choice).

Implementation notes
* A pair's state is read from its coin position (each coin is in one pair only):
  a long coin was opened on z > 2, a short coin on z < -2. The signal day is the
  entry (execution) day minus one day. The netted Bitcoin position is not used.
* Orders execute at the next day's close, before that day's decision, so
  ctx.holdings already includes them and no order is ever issued twice.
* The 2020-01-01 date stands for the full-history condition of rule 2, which the
  700-day window cannot check.
* When any pair signals, every open pair is reset to its target weights, sized
  with the same h that is used for its score.
* The 60-day window needs both prices on all 60 days and on day t. A pair with a
  missing price or zero standard deviation gives no signal; an open position is
  kept.
* If an open pair has no positive h (not expected in practice), its coin
  position is kept and its Bitcoin leg is taken as the rest of its 1/9 slice.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BTC = "BTC-USD"
COINS = [
    "ETH-USD",
    "XRP-USD",
    "BCH-USD",
    "ADA-USD",
    "LTC-USD",
    "XEM-USD",
    "XLM-USD",
    "NEO-USD",
    "DASH-USD",
]
SLICE = 1.0 / 9.0
SCORE_DAYS = 60
ENTRY_Z = 2.0
MIN_ENTRY_RETURNS = 300
MIN_EXIT_RETURNS = 90
FIRST_SIGNAL_DAY = pd.Timestamp("2020-01-01")


def _hedge(returns: pd.DataFrame, coin: str, year: int) -> tuple[int, float | None]:
    """Visible return count and OLS slope for signal year ``year``."""
    years = returns.index.year
    pair = returns.loc[(years >= year - 2) & (years <= year - 1), [BTC, coin]].dropna()
    count = len(pair)
    if count < 2:
        return count, None
    x = pair[BTC].to_numpy()
    y = pair[coin].to_numpy()
    dx = x - x.mean()
    sum_sq = float(np.dot(dx, dx))
    if sum_sq <= 0.0:
        return count, None
    slope = float(np.dot(dx, y - y.mean())) / sum_sq
    return count, slope if math.isfinite(slope) else None


def _score(prices: pd.DataFrame, coin: str, h: float) -> float | None:
    """z-score of today's gap against the 60 days before today."""
    window = prices[[BTC, coin]].iloc[-(SCORE_DAYS + 1):]
    if len(window) < SCORE_DAYS + 1 or not bool((window > 0.0).all().all()):
        return None
    gap = (h * np.log(window[BTC].to_numpy()) - np.log(window[coin].to_numpy())) / (1.0 + h)
    past = gap[:-1]
    std = float(past.std(ddof=1))
    if not std > 0.0:
        return None
    return float((gap[-1] - past.mean()) / std)


class Strategy(BaseStrategy):
    universe = [BTC, *COINS]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        returns = prices / prices.shift(1) - 1.0
        target: dict[str, float | None] = {}
        btc_target = 0.0
        signalled = False

        for coin in COINS:
            held = ctx.holdings.get(coin, 0.0)
            if held != 0.0:
                # side: +1 = long coin / short Bitcoin, -1 = the reverse.
                side = 1.0 if held > 0.0 else -1.0
                signal_day = ctx.entry_date[coin] - pd.Timedelta(days=1)
                count, h = _hedge(returns, coin, signal_day.year)
                if count < MIN_EXIT_RETURNS:
                    _, h = _hedge(returns, coin, ctx.date.year)
                if h is None or h <= 0.0:
                    target[coin] = None
                    btc_target -= side * (SLICE - min(abs(float(held)), SLICE))
                    continue
                z = _score(prices, coin, h)
                if z is not None and side * z <= 0.0:
                    signalled = True  # exit: the coin is left out of the target
                    continue
                target[coin] = None if z is None else side * SLICE / (1.0 + h)
                btc_target -= side * SLICE * h / (1.0 + h)
            elif ctx.date >= FIRST_SIGNAL_DAY:
                count, h = _hedge(returns, coin, ctx.date.year)
                if count < MIN_ENTRY_RETURNS or h is None or h <= 0.0:
                    continue
                z = _score(prices, coin, h)
                if z is None or abs(z) <= ENTRY_Z:
                    continue
                side = 1.0 if z > 0.0 else -1.0
                target[coin] = side * SLICE / (1.0 + h)
                btc_target -= side * SLICE * h / (1.0 + h)
                signalled = True

        if not signalled:
            return None
        target[BTC] = btc_target
        return target
