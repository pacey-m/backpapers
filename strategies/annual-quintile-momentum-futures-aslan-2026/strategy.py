"""Annual winner-loser quintile momentum across futures markets.

Paper: Aslan, S. and Sezgin Alp, Ö. (2026), "Borsa İstanbul Hisse Senedi
Piyasasında Momentum ve Zıtlık Stratejilerinin Kriz Dönemlerinde İncelenmesi",
Journal of Business Research - Turk 18(4), 3009-3025.
doi:10.20491/isarder.2026.2331

Rules (meta.json "rules"):
1. Universe: the 35 listed futures. At each ranking, a market is eligible only if
   it has a price at all 13 month-ends of the formation year (the previous
   December and the 12 months of the year being ranked).
2. Ranking dates are the last session of each December. At every month-end, use
   the ranking from the most recent December month-end (the current date if it is
   a December month-end); the formation window is the 12 months ending there.
3. For each eligible market, the score is the sum of its 12 monthly simple
   returns (month-end close over previous month-end close, minus 1) in the
   formation window. The paper subtracts the market index return each month; that
   is the same amount for every market and does not change the ranking, so it is
   omitted.
4. Sort markets by score from high to low. With N eligible markets, winners are
   the top n and losers the bottom n, where n = 20% of N rounded to the nearest
   whole number (our choice for rounding); n = 7 when N = 35.
5. Go long each winner with weight +1/n and short each loser with weight -1/n,
   giving 100% of NAV long and 100% short (leg size is our choice). All other
   markets have weight 0.
6. Hold the same winners and losers for 12 months, until the next December
   ranking. At each month-end in between, return the same equal weights, which
   resets the positions to equal weight (the monthly reset is our choice). There
   are no stops, filters or volatility scaling.

Implementation notes
* A month-end close is the last available price of each calendar month.
* The ranking is recomputed from history on every call, so no state is kept.
  The current year's December counts only when the decision date is its last
  session; the engine's forced initial decision (late December 2017, not a
  month-end) therefore uses the December 2016 ranking.
* lookback = 550 sessions reaches back to the December month-end two years
  before any decision date, which the oldest formation window needs.
* Score ties are broken by the order of the instruments in ``universe``.
* A selected market with no price on the decision date gets weight 0; the other
  weights are unchanged.
* Prices are back-adjusted, so only price ratios are used.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RANKING_MONTH = 12
FORMATION_MONTHS = 12
QUANTILE = 0.20


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 550

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ranked_today = ctx.date.month == RANKING_MONTH and ctx.is_month_end
        year = ctx.date.year if ranked_today else ctx.date.year - 1

        month_end = prices.groupby(prices.index.to_period("M")).last()
        periods = pd.period_range(
            end=pd.Period(year=year, month=RANKING_MONTH, freq="M"),
            periods=FORMATION_MONTHS + 1,
            freq="M",
        )
        window = month_end.reindex(index=periods, columns=self.universe)

        eligible = [t for t in self.universe if window[t].notna().all()]
        target = {t: 0.0 for t in self.universe}
        n = int(math.floor(QUANTILE * len(eligible) + 0.5))
        if n == 0:
            return target

        returns = (window / window.shift(1) - 1.0).iloc[1:]
        scores = returns.sum()
        # sorted() is stable, so ties keep the instrument order.
        ranked = sorted(eligible, key=lambda t: -float(scores[t]))

        current = prices.iloc[-1]
        for t in ranked[:n]:
            if pd.notna(current[t]):
                target[t] = 1.0 / n
        for t in ranked[-n:]:
            if pd.notna(current[t]):
                target[t] = -1.0 / n
        return target
