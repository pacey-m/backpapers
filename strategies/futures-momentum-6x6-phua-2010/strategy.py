"""Weekly 6x6 momentum across futures markets.

Paper: Phua, V., Chan, H., Faff, R. W. and Hudson, R. S. (2010), "The influence
of time, seasonality and market state on momentum: insights from the Australian
stock market", Applied Financial Economics 20(20), 1547-1563.
doi:10.1080/09603107.2010.510463

Rules (meta.json "rules"):
1. Universe: 35 futures markets (ES, NQ, YM, ZT, ZF, ZN, ZB, UB, CL, BZ, NG,
   RB, HO, GC, SI, HG, PL, PA, ZC, ZS, ZW, KE, ZM, ZL, LE, HE, GF, 6E, 6J, 6B,
   6A, 6C, 6S, 6M, 6N, each as a front contract =F) (our choice of markets in
   place of Australian stocks).
2. Ranking dates are Wednesdays. The portfolio is updated once a week: the
   decision is made at Tuesday's close so that the trade fills at Wednesday's
   close (our choice of timing). On all other days positions are left unchanged.
3. For a ranking Wednesday t, each market's formation return is
   P(t) / P(t-182 calendar days) - 1, using back-adjusted futures prices
   (26 weeks).
4. P(t) is the price on day t, or the latest earlier price if there is none.
   P(t-182) is the price on that day, or the next later price if there is none.
   A market is excluded from that ranking if either price used is more than 5
   calendar days away from its target date.
5. Sort the eligible markets by formation return into deciles. The winner group
   is the top k and the loser group the bottom k, where k is one tenth of the
   number of eligible markets rounded to the nearest whole number, halves up
   (4 when all 35 are eligible) (our choice of rounding).
6. Each cohort is long the winners and short the losers. At entry its positions
   are equal-weighted: +1/k of the cohort's capital in each winner and -1/k in
   each loser.
7. A cohort ranked on Wednesday t is opened one week later, on Wednesday t+7
   (one-week skip), and held for 26 weeks.
8. Buy and hold within a cohort: it is never reweighted. At a decision date d,
   the position of market i in a cohort entered on date e is its entry weight
   times P_i(d) / P_i(e), for longs and shorts alike. For the cohort about to be
   opened (e later than d) the ratio is 1.
9. Overlapping portfolios: a new cohort is formed every week. At a Tuesday
   decision date d the active cohorts are those ranked on t = d-6-7j calendar
   days for j = 0 to 25, each entered on t+7. The target weight of each market
   is the sum of its drifted positions in these cohorts divided by 26, so each
   cohort gets an equal 1/26 share of current NAV as its capital (our choice)
   and long and short positions net.
10. If the sum of absolute target weights exceeds 2, scale all weights down
    proportionally so that it equals 2 (our choice, engine limit). No
    volatility scaling, stops or other filters.

Implementation notes
* All date offsets are calendar days. A Tuesday that is not a session is never
  a decision date, so that week's update is skipped. This also applies to the
  engine's forced initial decision: unless it is a Tuesday, nothing is traded.
* Each market's prices are its non-missing observations. For the drift, P_i(e)
  is the first price on or after e (and on or before d) and P_i(d) the latest
  price on or before d. With no price between e and d, the ratio is 1.
* k is at least 1. With fewer than 2 eligible markets the cohort is empty.
  Ties in formation return are broken by the order of the instrument list.
* The cohort sum is always divided by 26, even when some cohorts are empty, and
  a cohort is not divided by its own current value.
* Non-positive prices give no meaningful ratio: such a market is left out of a
  ranking, and a non-positive entry price gives a drift ratio of 1.
* lookback = 700 sessions, well over the roughly 53 weeks needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_DAYS = 182
STALE_DAYS = 5
SKIP_DAYS = 7
COHORTS = 26
MAX_GROSS = 2.0
TUESDAY = 1
# Keeps a capped book from exceeding the limit through floating-point rounding.
ROUNDING_MARGIN = 1.0 - 1e-12


def formation_return(series: pd.Series, ranked: pd.Timestamp) -> float | None:
    """26-week return to the ranking date, or None if a price is missing or stale."""
    start_target = ranked - pd.Timedelta(days=FORMATION_DAYS)
    end_pos = int(series.index.searchsorted(ranked, side="right")) - 1
    start_pos = int(series.index.searchsorted(start_target, side="left"))
    if end_pos < 0 or start_pos >= len(series):
        return None
    if (ranked - series.index[end_pos]).days > STALE_DAYS:
        return None
    if (series.index[start_pos] - start_target).days > STALE_DAYS:
        return None
    start = float(series.iloc[start_pos])
    end = float(series.iloc[end_pos])
    if start <= 0.0 or end <= 0.0:
        return None
    return end / start - 1.0


def drift_ratio(series: pd.Series, entry: pd.Timestamp) -> float:
    """Price change from the entry date to the decision date (the last row)."""
    pos = int(series.index.searchsorted(entry, side="left"))
    if pos >= len(series):
        return 1.0
    entry_price = float(series.iloc[pos])
    if entry_price <= 0.0:
        return 1.0
    return float(series.iloc[-1]) / entry_price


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
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        decision = ctx.date
        if decision.day_of_week != TUESDAY:
            return None

        series = {t: prices[t].dropna() for t in self.universe}
        total = {t: 0.0 for t in self.universe}

        for j in range(COHORTS):
            ranked = decision - pd.Timedelta(days=6 + 7 * j)
            entry = ranked + pd.Timedelta(days=SKIP_DAYS)

            returns: dict[str, float] = {}
            for ticker in self.universe:
                value = formation_return(series[ticker], ranked)
                if value is not None:
                    returns[ticker] = value
            count = len(returns)
            if count < 2:
                continue

            # sorted() is stable, so ties keep the instrument-list order.
            order = sorted(returns, key=lambda t: -returns[t])
            k = max(1, (count + 5) // 10)  # count / 10, halves rounded up
            for side, group in ((1.0, order[:k]), (-1.0, order[-k:])):
                for ticker in group:
                    total[ticker] += side / k * drift_ratio(series[ticker], entry)

        target = {t: w / COHORTS for t, w in total.items()}
        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross * ROUNDING_MARGIN
            target = {t: w * scale for t, w in target.items()}
        return {t: float(w) for t, w in target.items() if w != 0.0}
