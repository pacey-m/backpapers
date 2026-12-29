"""Value and momentum everywhere (commodity and currency futures).

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985.
doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. Two groups are handled separately. Commodities: CL, BZ, NG, RB, HO, GC, SI,
   HG, PL, ZC, ZS, ZM, ZL, ZW, LE, GF, HE, KT, YO, CJ, TT (all =F). Currencies:
   6E, 6J, 6B, 6A, 6C, 6S, 6N (all =F) plus the US dollar, a member whose price
   is constant (return always zero) and which is never traded.
2. On the last session of each month t, take month-end closes. A market's
   momentum signal is its return from the month-end 12 months earlier to the
   month-end 1 month earlier: P(t-1) / P(t-12) - 1.
3. A market's value signal is minus its long-term return up to the current
   month-end, with no month skipped: -(P(t) / P(t-32) - 1). The authors use five
   years; 32 months is the longest window the engine supplies.
4. In each group, and separately for value and for momentum, rank the eligible
   markets on the signal (higher signal gets higher rank, ties get the average
   rank). Each weight is proportional to the rank minus the group's average rank,
   scaled so that the long weights sum to +1 and the short weights to -1. A
   market is eligible when it has month-end closes back to t-32; a group with
   fewer than 3 eligible markets gets no positions (our choice).
5. Each group's combination portfolio is half the value weights plus half the
   momentum weights, market by market. The two are not re-scaled after they are
   netted.
6. The two groups are weighted in proportion to the inverse of the volatility of
   their combination portfolios, with the two group weights rescaled to sum to 1.
   A market's final weight is its group weight times its combination weight. The
   dollar's weight is dropped, so the currency positions can be net long or short
   against the dollar.
7. A group's volatility is the standard deviation of the daily returns its
   current combination weights would have earned over the sessions from month-end
   t-32 to t (the authors' main results use full-sample volatility; their
   robustness check uses a rolling three-year estimate from daily returns). A
   missing daily return counts as zero (our choice).
8. Rebalance monthly to the new weights and hold them until the next month-end.
   No volatility target, filter or stop is applied; gross exposure is at most 2.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. The decision date's close is P(t). (On the engine's forced initial
  decision, which is not a month-end, the latest close stands in for it.)
* lookback = 700 sessions always reaches the month-end 32 months back.
* "Month-end closes back to t-32" is read as a positive close in every one of the
  33 months t-32 ... t.
* The dollar is a synthetic column with price 1.0. It counts towards a currency
  group's members (and its minimum of 3) and is removed from the returned weights
  without renormalising.
* The volatility window's daily returns are those after the month-end t-32 close
  up to and including t, applied to the combination weights as constant weights.
* A group with no positions or zero volatility is left out, so the other group
  gets weight 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

COMMODITIES = [
    "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
    "GC=F", "SI=F", "HG=F", "PL=F",
    "ZC=F", "ZS=F", "ZM=F", "ZL=F", "ZW=F",
    "LE=F", "GF=F", "HE=F",
    "KT=F", "YO=F", "CJ=F", "TT=F",
]
CURRENCIES = ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6N=F"]
DOLLAR = "USD"

MOMENTUM_MONTHS = 12
SKIP_MONTHS = 1
VALUE_MONTHS = 32
MIN_MARKETS = 3
VALUE_SHARE = 0.5


def rank_weights(signal: pd.Series) -> pd.Series:
    """Weights proportional to rank minus average rank; longs +1, shorts -1."""
    ranks = signal.rank(method="average")
    spread = ranks - ranks.mean()
    long_sum = float(spread[spread > 0.0].sum())
    if long_sum <= 0.0:
        return spread * 0.0
    return spread / long_sum


def combination_weights(month_end: pd.DataFrame) -> pd.Series:
    """Half value plus half momentum for one group (zero if not eligible)."""
    combo = pd.Series(0.0, index=month_end.columns)
    history = month_end.iloc[-(VALUE_MONTHS + 1):]
    eligible = history.columns[(history > 0.0).all()]
    if len(eligible) < MIN_MARKETS:
        return combo
    closes = history[eligible]
    momentum = closes.iloc[-1 - SKIP_MONTHS] / closes.iloc[-1 - MOMENTUM_MONTHS] - 1.0
    value = -(closes.iloc[-1] / closes.iloc[-1 - VALUE_MONTHS] - 1.0)
    mixed = VALUE_SHARE * rank_weights(value) + (1.0 - VALUE_SHARE) * rank_weights(momentum)
    combo.loc[eligible] = mixed
    return combo


class Strategy(BaseStrategy):
    universe = COMMODITIES + CURRENCIES
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        closes = prices.assign(**{DOLLAR: 1.0})
        months = closes.index.to_period("M")
        month_end = closes.groupby(months).last()
        if len(month_end) <= VALUE_MONTHS:
            return target

        start = closes.index[months == month_end.index[-1 - VALUE_MONTHS]][-1]
        daily = closes.pct_change(fill_method=None)
        daily = daily.loc[daily.index > start].fillna(0.0)

        combos: list[pd.Series] = []
        inverse_vols: list[float] = []
        for members in (COMMODITIES, CURRENCIES + [DOLLAR]):
            combo = combination_weights(month_end[members])
            vol = float(daily[members].dot(combo).std())
            if vol > 0.0:
                combos.append(combo)
                inverse_vols.append(1.0 / vol)

        total = sum(inverse_vols)
        for combo, inverse_vol in zip(combos, inverse_vols):
            group_weight = inverse_vol / total
            for ticker, weight in combo.items():
                if ticker != DOLLAR:
                    target[ticker] = float(group_weight * weight)
        return target
