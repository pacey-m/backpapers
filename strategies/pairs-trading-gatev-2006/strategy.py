"""Distance-method pairs trading in S&P 500 stocks.

Paper: Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006), "Pairs
Trading: Performance of a Relative-Value Arbitrage Rule", Review of Financial
Studies 19(3), 797-827. doi:10.1093/rfs/hhj020

Rules (meta.json "rules"):
1. Every session t is a decision date. Six overlapping pair portfolios are
   active. Their formation dates are the last sessions of each of the six
   calendar months before the month of t. A portfolio therefore trades for the
   six calendar months after its formation date and is then closed.
2. Formation window of a portfolio: the 252 sessions ending on its formation
   date. Eligible stocks are the S&P 500 columns provided on date t that have a
   positive price on every session of that window.
3. For each eligible stock, build a normalized price series: the adjusted close
   divided by the adjusted close on the first session of the formation window.
4. For every unordered pair of eligible stocks, compute the distance as the sum
   of squared daily differences between their two normalized series over the
   formation window. Keep the 20 pairs with the smallest distance, with no
   sector restriction. A stock may appear in more than one pair.
5. For each selected pair, compute sigma, the standard deviation of the daily
   difference between the two normalized series over the formation window. Skip
   a pair whose sigma is zero.
6. Trading period: restart both normalized prices at 1 on the formation date
   (price divided by the price on the formation date). The spread is the first
   stock's restarted price minus the second's. Walk through the sessions after
   the formation date up to t, in order.
7. When a pair is closed and the absolute spread is greater than 2 sigma at a
   close, open it: short the stock with the higher normalized price and go long
   the other, in equal dollar amounts.
8. When a pair is open, close it at the first close where the spread is zero or
   has the opposite sign from the spread on the opening day (the prices have
   crossed). A closed pair may open again later in the same trading period, from
   the next session on.
9. A pair still open when its six-month trading period ends is closed: its
   portfolio is no longer among the six active ones.
10. If either stock of a selected pair has no price on a session of the trading
    period, close the pair and do not reopen it.
11. Sizing with committed capital: each of the 6 portfolios gets one sixth of
    NAV, split over 20 pair slots. Each open pair has weight +1/120 in its long
    stock and -1/120 in its short stock. Closed or skipped slots stay in cash.
    Net the weights of each stock across all pairs and portfolios. Gross
    exposure is therefore at most 2.
12. Trade only when something changes: if the set of open positions (portfolio,
    pair, direction) at t is the same as at the previous session, return no
    change. Otherwise return the full netted target weights. Orders execute at
    the next session's close, which gives a one-day delay between signal and
    trade.

Implementation notes
* The function is stateless: every call rebuilds the portfolios from the price
  window. Month-ends are the last session in the window of each calendar month
  before t's month, so t itself is never a formation date.
* A portfolio with fewer than 252 sessions up to its formation date stays in cash.
* The previous session's open positions use today's columns and are read one
  step earlier in the same replay. On the first session of a month they come
  from the previous set of six portfolios.
* Sigma is the sample standard deviation (ddof = 1).
* Ties in distance are broken by ticker order. The "first" stock of a pair is
  the one that comes first alphabetically.
* A skipped pair (zero sigma) keeps its slot empty; it is not replaced.
* A missing or non-positive price counts as "no price".
* The target is also returned when the tickers actually held differ from those
  with a non-zero target weight (the first call, or names that left the index).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_SESSIONS = 252
PORTFOLIOS = 6
TOP_PAIRS = 20
ENTRY_SIGMAS = 2.0
PAIR_WEIGHT = 1.0 / (PORTFOLIOS * TOP_PAIRS)


def _closest_pairs(window: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Column indices and sigma of the closest pairs in a complete price window."""
    norm = window / window[0]
    squares = (norm ** 2).sum(axis=0)
    distance = squares[:, None] + squares[None, :] - 2.0 * (norm.T @ norm)
    first, second = np.triu_indices(norm.shape[1], k=1)
    flat = distance[first, second]
    if flat.size > TOP_PAIRS:
        cutoff = np.partition(flat, TOP_PAIRS - 1)[TOP_PAIRS - 1]
        candidates = np.flatnonzero(flat <= cutoff)
    else:
        candidates = np.arange(flat.size)
    chosen = candidates[np.argsort(flat[candidates], kind="stable")][:TOP_PAIRS]
    first, second = first[chosen], second[chosen]
    sigma = (norm[:, first] - norm[:, second]).std(axis=0, ddof=1)
    return first, second, sigma


def _replay(spread: np.ndarray, threshold: float) -> tuple[int, int]:
    """Position in the first stock (+1, -1 or 0) at the closes of t-1 and t.

    ``spread`` holds the sessions after the formation date up to t.
    """
    previous = 0
    direction = 0
    dead = False
    for value in spread.tolist():
        previous = direction
        if dead or math.isnan(value):
            dead = True
            direction = 0
        elif direction == 0:
            if abs(value) > threshold:
                direction = -1 if value > 0.0 else 1
        elif value * direction >= 0.0:
            # Zero, or opposite in sign to the opening spread: prices crossed.
            direction = 0
    return previous, direction


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        tickers = sorted(prices.columns)
        raw = prices[tickers].to_numpy(dtype=float)
        closes = np.where(raw > 0.0, raw, np.nan)

        months = prices.index.to_period("M")
        month_ends = np.flatnonzero(months[:-1] != months[1:]).tolist()
        active_now = month_ends[-PORTFOLIOS:]
        if len(months) > 1 and months[-2] != months[-1]:
            # t is the first session of its month: t-1 had the previous six.
            active_before = month_ends[:-1][-PORTFOLIOS:]
        else:
            active_before = active_now

        open_now: set[tuple[int, str, str, int]] = set()
        open_before: set[tuple[int, str, str, int]] = set()
        for formed in sorted(set(active_now) | set(active_before)):
            start = formed - FORMATION_SESSIONS + 1
            if start < 0:
                continue
            window = closes[start:formed + 1]
            eligible = np.flatnonzero(np.isfinite(window).all(axis=0))
            if eligible.size < 2:
                continue
            first, second, sigma = _closest_pairs(window[:, eligible])
            for i, j, pair_sigma in zip(eligible[first], eligible[second], sigma):
                if not pair_sigma > 0.0:
                    continue
                spread = (
                    closes[formed + 1:, i] / closes[formed, i]
                    - closes[formed + 1:, j] / closes[formed, j]
                )
                before, now = _replay(spread, ENTRY_SIGMAS * float(pair_sigma))
                if before != 0 and formed in active_before:
                    open_before.add((formed, tickers[i], tickers[j], before))
                if now != 0 and formed in active_now:
                    open_now.add((formed, tickers[i], tickers[j], now))

        # Net in whole pair units so that offsetting legs cancel exactly.
        units: dict[str, int] = {}
        for _, first_name, second_name, direction in sorted(open_now):
            units[first_name] = units.get(first_name, 0) + direction
            units[second_name] = units.get(second_name, 0) - direction
        target = {name: float(n * PAIR_WEIGHT) for name, n in units.items() if n != 0}

        if open_now == open_before and set(ctx.holdings) == set(target):
            return None
        return target
