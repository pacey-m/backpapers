"""Twin-ETF pairs trading: close substitutes from different sponsors.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean
Reversion Fails to Pay What Investors Capture after Execution and Costs",
arXiv:2612.49486.

Rules (meta.json "rules"):
1. Ten pairs, written as (first fund, second fund): (SPY, IVV), (MDY, IJH),
   (XLF, IYF), (XLE, IYE), (XLB, IYM), (XLK, IYW), (XLV, IYH), (XLY, IYC),
   (GLD, IAU), (JNK, HYG). The State Street fund is listed first. The first
   eight are the equity pairs (S&P 500, MidCap 400 and six sectors, taken to be
   the six sectors of the paper's sector-industry test pairs, our choice),
   followed by the gold pair and one high-yield bond pair.
2. Hedge slope h of a pair, fixed for each calendar year: the OLS slope, with an
   intercept (our choice), of the second fund's daily simple returns on the
   first fund's daily simple returns over the two preceding calendar years. If
   the price window does not reach back to the start of those two years, use
   all of their sessions that are visible (our choice).
3. On each session t, the gap is g = (h ln P1 - ln P2) / (1 + h), where P1 and
   P2 are the adjusted closes of the first and second fund. The score is
   z = (g_t - mean) / sd, where mean and sd are taken over the gaps of the
   previous 60 sessions, t-60 to t-1, all computed with the same h. The sample
   standard deviation is used (our choice).
4. Entry, only for a pair with no open position: if z > +2, short the first fund
   and buy the second. If z < -2, buy the first fund and short the second. The
   signal is read at the close and the trade is filled at the next session's
   close.
5. Size: each pair has a fixed slice of 1/10 of NAV, measured as the gross
   amount of its two legs. The first fund's leg is (1/10) h/(1+h) and the second
   fund's leg is (1/10) /(1+h), on opposite sides. Slices of pairs without a
   position stay in cash, and gross exposure never exceeds 1.
6. Exit: keep computing the score daily, with a 60-session average that moves
   forward each day. Close a position that shorted the first fund when z <= 0,
   and one that bought the first fund when z >= 0. The order fills at the next
   session's close. There is no stop, time limit or year-end close.
7. An open trade keeps the hedge slope of its signal day, both for its two
   weights and for the score that decides the exit, even after a new calendar
   year begins.
8. New target weights are returned only on sessions when at least one pair opens
   or closes a position. On all other sessions the function returns no change.

Implementation notes
* A pair's state is read from ctx.holdings. The signal day of an open trade is
  the session before its entry fill (ctx.entry_date), and that day's calendar
  year selects h.
* Regression returns are those dated within the two calendar years before the
  signal year. A pair is skipped with fewer than 250 such observations.
* lookback = 754 sessions is the most that the warm-up data can fill at the
  first decision. It covers both preceding years for nearly every new signal;
  very late in a year, and for a trade carried into a later year, the earliest
  sessions of the regression years may have left the window, and h then uses
  the sessions still visible (rule 2).
* If the slope of an open trade cannot be rebuilt at all, its two legs are kept.
* A pair that closes on session t is not checked for entry on t.
* When any pair trades, all open pairs are set back to their target weights.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    ("SPY", "IVV"),
    ("MDY", "IJH"),
    ("XLF", "IYF"),
    ("XLE", "IYE"),
    ("XLB", "IYM"),
    ("XLK", "IYW"),
    ("XLV", "IYH"),
    ("XLY", "IYC"),
    ("GLD", "IAU"),
    ("JNK", "HYG"),
]
SLICE = 0.10
SCORE_WINDOW = 60
ENTRY_Z = 2.0
HEDGE_YEARS = 2
MIN_RETURNS = 250


def hedge_slope(returns: pd.DataFrame, first: str, second: str, year: int) -> float | None:
    """OLS slope of second on first over the two calendar years before ``year``."""
    years = returns.index.year
    in_sample = (years >= year - HEDGE_YEARS) & (years < year)
    sample = returns.loc[in_sample, [first, second]].dropna()
    if len(sample) < MIN_RETURNS:
        return None
    x = sample[first].to_numpy()
    y = sample[second].to_numpy()
    dx = x - x.mean()
    denominator = float((dx ** 2).sum())
    if denominator <= 0.0:
        return None
    slope = float((dx * (y - y.mean())).sum()) / denominator
    if not math.isfinite(slope) or slope <= 0.0:
        return None
    return slope


def gap_score(prices: pd.DataFrame, first: str, second: str, slope: float) -> float | None:
    """z-score of today's gap against the gaps of the previous 60 sessions."""
    recent = prices[[first, second]].iloc[-(SCORE_WINDOW + 1):]
    if len(recent) < SCORE_WINDOW + 1:
        return None
    log_first = np.log(recent[first].to_numpy())
    log_second = np.log(recent[second].to_numpy())
    gap = (slope * log_first - log_second) / (1.0 + slope)
    previous = gap[:-1]
    sd = float(previous.std(ddof=1))
    if not math.isfinite(sd) or sd <= 0.0:
        return None
    z = float((gap[-1] - previous.mean()) / sd)
    return z if math.isfinite(z) else None


def signal_year(prices: pd.DataFrame, ctx: Context, first: str, second: str) -> int | None:
    """Calendar year of the session before the open trade's entry fill."""
    leg = first if first in ctx.entry_date else second
    entered = ctx.entry_date.get(leg)
    if entered is None:
        return None
    position = int(prices.index.searchsorted(entered))
    if position == 0:
        return None
    return int(prices.index[position - 1].year)


class Strategy(BaseStrategy):
    universe = [ticker for pair in PAIRS for ticker in pair]
    rebalance = "D"
    lookback = 754

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        returns = prices[self.universe].pct_change()
        targets: dict[str, float | None] = {ticker: 0.0 for ticker in self.universe}
        traded = False

        for first, second in PAIRS:
            held = first in ctx.holdings or second in ctx.holdings
            # side: +1 = long the first fund, -1 = short the first fund.
            if held:
                if first in ctx.holdings:
                    side = 1.0 if ctx.holdings[first] > 0.0 else -1.0
                else:
                    side = -1.0 if ctx.holdings[second] > 0.0 else 1.0
                year = signal_year(prices, ctx, first, second)
                slope = None if year is None else hedge_slope(returns, first, second, year)
                if slope is None:
                    targets[first] = None
                    targets[second] = None
                    continue
                z = gap_score(prices, first, second, slope)
                if z is not None and ((side < 0.0 and z <= 0.0) or (side > 0.0 and z >= 0.0)):
                    traded = True  # exit: both targets stay at zero
                    continue
            else:
                slope = hedge_slope(returns, first, second, ctx.date.year)
                if slope is None:
                    continue
                z = gap_score(prices, first, second, slope)
                if z is None or abs(z) <= ENTRY_Z:
                    continue
                side = -1.0 if z > 0.0 else 1.0
                traded = True

            targets[first] = float(side * SLICE * slope / (1.0 + slope))
            targets[second] = float(-side * SLICE / (1.0 + slope))

        return targets if traded else None
