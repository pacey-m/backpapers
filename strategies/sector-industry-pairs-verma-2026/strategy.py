"""Pairs trading sector ETFs against their industry ETFs.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean
Reversion Fails to Pay What Investors Capture after Execution and Costs".
arXiv:2612.49486

Rules (meta.json "rules"):
1. Trade eleven pairs (sector ETF / industry ETF): XLE/XES, XLB/XME, XLF/KBE,
   XLF/KRE, XLF/KIE, XLF/KCE, XLV/XBI, XLV/XPH, XLK/XSD, XLY/XHB, XLY/XRT. The
   energy pair XLE/XOP is not traded.
2. Hedge: for each pair and each calendar year, h is the slope of a regression
   of the industry fund's daily returns on the sector fund's daily returns
   (simple returns, with intercept, our choice) over the two preceding calendar
   years. It is re-estimated each January and held fixed for the whole year. A
   position puts h/(1+h) of its size in the sector fund and 1/(1+h) in the
   industry fund, on opposite sides.
3. Gap and score: on each session t,
   g_t = (h * ln(sector close) - ln(industry close)) / (1 + h) on adjusted
   closes. The score is z_t = (g_t - mean) / sd, where mean and sd (sample
   standard deviation, our choice) are taken over the 60 sessions before t, not
   including t, with every gap in the window computed with the current year's h.
4. Entry: when a pair is flat and z_t > 2, go short the sector fund and long the
   industry fund. When z_t < -2, go long the sector fund and short the industry
   fund. The signal is read at the close and the trade is made at the next
   session's close. Each pair holds at most one position at a time, and any flat
   day with the score beyond the threshold opens one, without requiring a fresh
   crossing (our choice).
5. Exit: a position opened on z > 2 gets its exit signal on the first later
   session with z <= 0, and one opened on z < -2 on the first later session with
   z >= 0. It is closed at the following session's close. There is no stop-loss
   or time limit. If the same session's score is beyond the opposite entry
   threshold, the position is reversed (our choice).
6. Year end: all positions are closed at the close of the last session of each
   calendar year, so the order is decided at the second-to-last session. No
   position is opened on a signal from either of the last two sessions (our
   choice); signals start again with the new hedge on the first session of
   January.
7. Sizing: capital is split equally among the eleven pairs, so each open pair
   has gross exposure of 1/11 of NAV (sector leg h/(11*(1+h)), industry leg
   1/(11*(1+h))). Flat pairs stay in cash. Positions in a sector fund shared by
   several pairs are added together. There is no stress filter and no volatility
   scaling. Weights are reset to these targets only on sessions when some pair
   opens, closes or reverses; otherwise nothing is traded (our choice).

Implementation notes
* No state is kept. Every position is closed at year end, so each pair's state
  is rebuilt by replaying the rules from the first session of the decision
  date's year, with that year's h. Pair states are not read from the weights,
  because sector funds are shared between pairs and netted.
* expanding = True only so that the window always holds both estimation years in
  full, plus the close before them; rows are then selected by calendar year.
* The last two sessions of a year come from ctx.sessions_left_in_month.
* Each session is processed as: exit test first, then the entry test if flat.
* A pair with a missing price on a date keeps its state. A pair whose h cannot
  be estimated or is not positive is not traded that year.
* The target vector is also sent if some pair is open but nothing is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = (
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
)
PAIR_SIZE = 1.0 / len(PAIRS)
HEDGE_YEARS = 2
Z_WINDOW = 60
ENTRY_Z = 2.0


def _hedge(sector: np.ndarray, industry: np.ndarray) -> float | None:
    """Slope of industry returns on sector returns (with intercept)."""
    valid = ~(np.isnan(sector) | np.isnan(industry))
    x, y = sector[valid], industry[valid]
    if x.size < 2:
        return None
    dx = x - x.mean()
    variation = float(dx @ dx)
    if variation <= 0.0:
        return None
    slope = float(dx @ (y - y.mean())) / variation
    return slope if slope > 0.0 else None


def _scores(sector: pd.Series, industry: pd.Series, h: float) -> pd.Series:
    """z-score of the gap against the 60 sessions before each date."""
    gap = ((h * np.log(sector) - np.log(industry)) / (1.0 + h)).dropna()
    past = gap.shift(1).rolling(Z_WINDOW)
    sd = past.std()
    return (gap - past.mean()) / sd.where(sd > 0.0)


def _replay(scores: np.ndarray, blocked: int) -> tuple[int, int]:
    """Pair state on the previous and the latest session of the year.

    +1 = long sector, short industry; -1 = short sector, long industry. The last
    ``blocked`` rows are among the year's last two sessions: always flat.
    """
    previous = state = 0
    first_blocked = len(scores) - blocked
    for i, score in enumerate(scores):
        previous = state
        if i >= first_blocked:
            state = 0
            continue
        if np.isnan(score):
            continue
        if (state == -1 and score <= 0.0) or (state == 1 and score >= 0.0):
            state = 0
        if state == 0:
            if score > ENTRY_Z:
                state = -1
            elif score < -ENTRY_Z:
                state = 1
    return previous, state


class Strategy(BaseStrategy):
    universe = [
        "XLE", "XLB", "XLF", "XLV", "XLK", "XLY",
        "XES", "XME", "KBE", "KRE", "KIE", "KCE", "XBI", "XPH", "XSD", "XHB", "XRT",
    ]
    rebalance = "D"
    expanding = True
    lookback = 750

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        year = ctx.date.year
        years = np.asarray(prices.index.year)
        estimation = (years >= year - HEDGE_YEARS) & (years < year)
        returns = (prices / prices.shift(1) - 1.0).loc[estimation]
        recent = prices.loc[years >= year - 1]
        this_year = prices.index[years == year]
        blocked = max(0, 2 - ctx.sessions_left_in_month) if ctx.date.month == 12 else 0

        targets = {ticker: 0.0 for ticker in self.universe}
        changed = False
        any_open = False
        for sector, industry in PAIRS:
            h = _hedge(returns[sector].to_numpy(), returns[industry].to_numpy())
            if h is None:
                continue
            scores = _scores(recent[sector], recent[industry], h).reindex(this_year)
            previous, state = _replay(scores.to_numpy(), blocked)
            if state != previous:
                changed = True
            if state != 0:
                any_open = True
                unit = PAIR_SIZE / (1.0 + h)
                targets[sector] += state * h * unit
                targets[industry] -= state * unit

        if changed or (any_open and not ctx.holdings):
            return targets
        return None
