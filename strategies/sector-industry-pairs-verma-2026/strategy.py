"""Pairs trading sector ETFs against their industry ETFs.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean
Reversion Fails to Pay What Investors Capture after Execution and Costs".
arXiv:2612.49486

Rules (meta.json "rules"):
1. Trade eleven pairs, written as (sector fund S, industry fund I): (XLE, XES),
   (XLB, XME), (XLF, KBE), (XLF, KRE), (XLF, KIE), (XLF, KCE), (XLV, XBI),
   (XLV, XPH), (XLK, XSD), (XLY, XHB), (XLY, XRT).
2. Give each pair one eleventh of NAV as its gross position when it is open. A
   pair without a position leaves its eleventh in cash, and capital is never
   shifted between pairs.
3. For each calendar year Y and each pair, fix a hedge slope h for the whole
   year: the OLS slope (with intercept) of I's daily simple returns on S's daily
   simple returns, using the last 440 daily returns that end on the final
   session of year Y-1 (our choice of length; the paper uses the two full
   preceding calendar years).
4. Every session t, compute the hedged gap g = (h * ln(P_S) - ln(P_I)) / (1 + h)
   from adjusted closes, using the current year's h. The score is
   z = (g_t - mean) / sd, where mean and sd (sample standard deviation, our
   choice) are taken over the 60 sessions before t, not including t.
5. When a pair is flat and the close-based score is above +2, I looks
   undervalued: buy I and short S. When the score is below -2, buy S and short
   I. The trade executes at the next session's close. A pair that is flat on any
   day with |z| > 2 opens (our choice: no fresh crossing of the threshold is
   required).
6. Within a pair's eleventh, the S leg has size h/(1+h) and the I leg 1/(1+h),
   on opposite sides, with h fixed for the life of the trade. The weight of each
   ticker is the sum of its legs over all open pairs.
7. Close a pair when its score returns to zero: a long-I/short-S trade (opened
   at z > 2) exits when z <= 0, and a long-S/short-I trade (opened at z < -2)
   exits when z >= 0. The exit executes at the next session's close. There is no
   stop-loss and no time limit. A pair does not reopen on the same day as its
   exit signal (our choice).
8. Close all positions at the end of each year: from the second-to-last session
   of December set every weight to zero, so that the portfolio is flat at the
   year's last close, and open nothing until the first session of the new year,
   when every pair starts flat with the new h.

Implementation notes
* No state is kept between calls. Each decision replays every pair from the
  first session of the current year, starting flat, with that year's h.
* The full netted target vector is returned when any pair opens or closes and on
  the first session of a year; otherwise None (no change). So open pairs are
  reset to their target weights only when some pair trades.
* The year-end window is December with at most one session left in the month.
* Scores for early January use gaps from the prior year, computed with the new h.
* A pair is flat if its h is not a positive number (all year) or its score is
  not finite (missing price or zero standard deviation).
* lookback = 700 sessions covers the 441 closes before the year that give 440
  returns, plus every session of the current year.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (sector fund S, industry fund I)
PAIRS = [
    ("XLE", "XES"),
    ("XLB", "XME"),
    ("XLF", "KBE"),
    ("XLF", "KRE"),
    ("XLF", "KIE"),
    ("XLF", "KCE"),
    ("XLV", "XBI"),
    ("XLV", "XPH"),
    ("XLK", "XSD"),
    ("XLY", "XHB"),
    ("XLY", "XRT"),
]
PAIR_SIZE = 1.0 / len(PAIRS)
HEDGE_RETURNS = 440
SCORE_WINDOW = 60
ENTRY_Z = 2.0


def _hedge_slope(history: pd.DataFrame, sector: str, industry: str) -> float:
    """OLS slope of industry returns on sector returns up to the prior year end."""
    closes = history[[sector, industry]].iloc[-(HEDGE_RETURNS + 1):]
    returns = (closes / closes.shift(1) - 1.0).dropna()
    if len(returns) < 2:
        return math.nan
    x = returns[sector] - returns[sector].mean()
    y = returns[industry] - returns[industry].mean()
    variance = float((x * x).sum())
    if variance <= 0.0:
        return math.nan
    return float((x * y).sum()) / variance


def _year_scores(prices: pd.DataFrame, sector: str, industry: str,
                 h: float, n_prior: int) -> np.ndarray:
    """Score z for every session of the current year up to the decision date."""
    segment = prices.iloc[max(n_prior - SCORE_WINDOW, 0):]
    gap = (h * np.log(segment[sector]) - np.log(segment[industry])) / (1.0 + h)
    past = gap.shift(1).rolling(SCORE_WINDOW)
    z = (gap - past.mean()) / past.std()
    return z.to_numpy()[-(len(prices) - n_prior):]


def _replay(scores: np.ndarray) -> tuple[int, int]:
    """Pair state after the previous session and after today.

    +1 = long I / short S, -1 = long S / short I, 0 = flat.
    """
    previous = state = 0
    for z in scores:
        previous = state
        if not math.isfinite(z):
            state = 0
        elif state == 0:
            if z > ENTRY_Z:
                state = 1
            elif z < -ENTRY_Z:
                state = -1
        elif state * z <= 0.0:
            state = 0
    return previous, state


class Strategy(BaseStrategy):
    universe = [
        "XLE", "XLB", "XLF", "XLV", "XLK", "XLY",
        "XES", "XME", "KBE", "KRE", "KIE", "KCE",
        "XBI", "XPH", "XSD", "XHB", "XRT",
    ]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = {t: 0.0 for t in self.universe}
        if ctx.date.month == 12 and ctx.sessions_left_in_month <= 1:
            return target

        n_prior = int((prices.index.year < ctx.date.year).sum())
        history = prices.iloc[:n_prior]
        changed = len(prices) - n_prior == 1  # first session of the year

        for sector, industry in PAIRS:
            h = _hedge_slope(history, sector, industry)
            if not (math.isfinite(h) and h > 0.0):
                continue
            previous, state = _replay(_year_scores(prices, sector, industry, h, n_prior))
            changed = changed or state != previous
            target[industry] += state * PAIR_SIZE / (1.0 + h)
            target[sector] -= state * PAIR_SIZE * h / (1.0 + h)

        return target if changed else None
