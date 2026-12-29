"""Value and momentum everywhere (commodity and currency futures).

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985. doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. Two asset-class groups are traded, each ranked only within itself.
   Currencies: 6E, 6J, 6B, 6A, 6C, 6S and 6N futures plus the US dollar, which
   is a ranked member whose return and both signals are always zero and which is
   never traded. Commodities: CL, BZ, NG, RB, HO, GC, SI, HG, PL, ZC, ZS, ZW,
   ZM, ZL, LE, HE, GF, KT, YO, CJ and TT futures.
2. Rebalance on the last session of each month, using month-end values of each
   future's back-adjusted price series up to and including that day, and hold
   until the next month-end.
3. Momentum signal of each market: the cumulative return over the past 12 months
   skipping the most recent month, that is P(month-end t-1) / P(month-end t-12)
   - 1. The US dollar's signal is 0.
4. Value signal of each market: the negative of its long-term return up to the
   current month-end, with no month skipped, that is -(P(t) / P(month-end t-32)
   - 1). The paper uses 5 years; 32 months (our choice) is the longest window
   the engine can supply. The US dollar's signal is 0.
5. In each group and separately for value and momentum, rank the eligible
   markets by the signal (higher signal gets a higher rank, ties get the average
   rank). Set each weight proportional to its rank minus the group's average
   rank, scaled so the long weights sum to +1 and the short weights to -1. A
   future is eligible only if it has the prices its signal needs (our choice).
6. Separately for value and for momentum, combine the two groups with weights
   proportional to the inverse of each group portfolio's volatility, normalised
   to sum to 1. Volatility is the standard deviation of the daily returns that
   the group's current weights would have had over the last 672 sessions (our
   choice of an ex-ante estimate in place of the paper's full-sample figure).
7. Final position of each future = 0.5 x its weight in the combined value
   portfolio + 0.5 x its weight in the combined momentum portfolio. The US
   dollar weight is dropped (it is the cash leg). There is no further volatility
   target, leverage, filter or stop.

Implementation notes
* Month-end prices are the last available price of each calendar month in the
  window; t is the decision month. (At the engine's one forced initial decision,
  which is not a month-end, the latest close stands in for the current
  month-end.)
* lookback = 700 sessions covers the 33 month-ends value needs and the 673
  prices behind 672 daily returns.
* Volatility uses simple daily returns, with missing returns set to 0. The US
  dollar is a zero-return member, so it adds nothing to the group's return. At
  least 250 returns are required.
* A group with fewer than 3 eligible members (the US dollar counts as one) or
  zero volatility for a signal is dropped for that signal, and the other group's
  weight is renormalised. A group whose signals are all tied has zero weights,
  hence zero volatility, and is dropped in the same way.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CURRENCIES = ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6N=F"]
COMMODITIES = [
    "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
    "GC=F", "SI=F", "HG=F", "PL=F",
    "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
    "LE=F", "HE=F", "GF=F",
    "KT=F", "YO=F", "CJ=F", "TT=F",
]
DOLLAR = "USD"

MOMENTUM_START = 12
MOMENTUM_SKIP = 1
VALUE_MONTHS = 32
VOL_WINDOW = 672
MIN_VOL_RETURNS = 250
MIN_MEMBERS = 3
STYLE_WEIGHT = 0.5


def _rank_weights(signal: pd.Series) -> pd.Series:
    """Weights proportional to rank minus average rank, +1 long and -1 short."""
    ranks = signal.rank(method="average")
    demeaned = ranks - ranks.mean()
    long_sum = float(demeaned[demeaned > 0.0].sum())
    if long_sum <= 0.0:
        return demeaned * 0.0
    return demeaned / long_sum


def _combine_groups(signal: pd.Series, returns: pd.DataFrame) -> pd.Series:
    """One style's portfolio: the two group portfolios weighted by inverse volatility."""
    combined = pd.Series(0.0, index=CURRENCIES + COMMODITIES)
    if len(returns) < MIN_VOL_RETURNS:
        return combined

    books: list[tuple[pd.Series, float]] = []
    for members, has_dollar in ((CURRENCIES, True), (COMMODITIES, False)):
        eligible = signal[members].replace([np.inf, -np.inf], np.nan).dropna()
        if has_dollar:
            eligible = pd.concat([eligible, pd.Series({DOLLAR: 0.0})])
        if len(eligible) < MIN_MEMBERS:
            continue
        # The dollar is ranked but then dropped: it is the cash leg with zero return.
        book = _rank_weights(eligible).drop(DOLLAR, errors="ignore")
        daily = returns[list(book.index)].mul(book, axis=1).sum(axis=1)
        vol = float(daily.std(ddof=1))
        if not vol > 0.0:
            continue
        books.append((book, 1.0 / vol))

    total = sum(inverse for _, inverse in books)
    for book, inverse in books:
        combined.loc[book.index] = book * (inverse / total)
    return combined


class Strategy(BaseStrategy):
    universe = CURRENCIES + COMMODITIES
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()

        def lagged(months: int) -> pd.Series:
            if len(month_end) <= months:
                return pd.Series(np.nan, index=month_end.columns)
            return month_end.iloc[-1 - months]

        momentum = lagged(MOMENTUM_SKIP) / lagged(MOMENTUM_START) - 1.0
        value = -(lagged(0) / lagged(VALUE_MONTHS) - 1.0)

        daily = (prices / prices.shift(1) - 1.0).iloc[1:].iloc[-VOL_WINDOW:]
        returns = daily.replace([np.inf, -np.inf], np.nan).fillna(0.0)

        target = (
            STYLE_WEIGHT * _combine_groups(value, returns)
            + STYLE_WEIGHT * _combine_groups(momentum, returns)
        )
        return {t: float(target[t]) for t in self.universe}
