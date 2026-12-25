"""Sin stocks minus comparable consumer stocks.

Paper: Hong, H. G. and Kacperczyk, M. T. (2009), "The price of sin: The effects
of social norms on markets", Journal of Financial Economics.
doi:10.1016/j.jfineco.2008.09.001

Rules (meta.json "rules"):
1. Rebalance at the last session of each month, using the S&P 500 members on
   that date.
2. Sin list (fixed industry classification by ticker): tobacco MO, PM, RAI;
   alcohol STZ, BF-B, TAP; gaming WYNN, LVS, MGM, CZR, PENN.
3. Comparable list, food: ADM, BG, CAG, CPB, GIS, HRL, HSY, K, KHC, LW, MDLZ,
   MJN, MKC, SJM, TSN.
4. Comparable list, soft drinks: KO, PEP, DPS, KDP, MNST, CCE.
5. Comparable list, entertainment: DIS, NFLX, LYV, TKO.
6. Comparable list, restaurants and hotels: MCD, SBUX, YUM, CMG, DRI, DPZ, MAR,
   HLT, WYN, HOT.
7. On each rebalance date, a leg's eligible stocks are the tickers on its list
   that are S&P 500 members on that date and have a valid adjusted close on that
   date.
8. Long leg: equal weights over the eligible sin stocks, summing to +100% of NAV.
9. Short leg: equal weights over all eligible comparable stocks (one pooled
   basket, not weighted by industry), summing to -100% of NAV.
10. If either leg has fewer than 3 eligible stocks, hold nothing (all weights
    zero) until the next rebalance.

Implementation notes
* The columns of ``prices`` are the point-in-time S&P 500 members on the
  decision date. A listed ticker that is not among them is skipped, and so is
  one whose close on the decision date is NaN.
* Each company is a tuple of the symbols it may appear under, and at most one of
  them is used, so no company is counted twice: BF-B / BF.B (Brown-Forman),
  WYN / WYND (Wyndham) and KDP / DPS (Dr Pepper Snapple, renamed Keurig Dr
  Pepper).
* Only the decision date's closes are needed, so lookback = 1.
* The engine's forced initial decision, which is not a month-end, applies the
  same selection.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_STOCKS = 3
LEG_GROSS = 1.0

SIN_COMPANIES = (
    # Tobacco
    ("MO",), ("PM",), ("RAI",),
    # Alcohol
    ("STZ",), ("BF-B", "BF.B"), ("TAP",),
    # Gaming
    ("WYNN",), ("LVS",), ("MGM",), ("CZR",), ("PENN",),
)

COMPARABLE_COMPANIES = (
    # Food
    ("ADM",), ("BG",), ("CAG",), ("CPB",), ("GIS",), ("HRL",), ("HSY",), ("K",),
    ("KHC",), ("LW",), ("MDLZ",), ("MJN",), ("MKC",), ("SJM",), ("TSN",),
    # Soft drinks
    ("KO",), ("PEP",), ("KDP", "DPS"), ("MNST",), ("CCE",),
    # Entertainment
    ("DIS",), ("NFLX",), ("LYV",), ("TKO",),
    # Restaurants and hotels
    ("MCD",), ("SBUX",), ("YUM",), ("CMG",), ("DRI",), ("DPZ",), ("MAR",),
    ("HLT",), ("WYN", "WYND"), ("HOT",),
)


def _eligible(companies: tuple[tuple[str, ...], ...], close: pd.Series) -> list[str]:
    """One symbol per company that is a member and has a close on the decision date."""
    chosen: list[str] = []
    for symbols in companies:
        for ticker in symbols:
            if ticker in close.index and pd.notna(close[ticker]):
                chosen.append(ticker)
                break
    return chosen


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        target = {ticker: 0.0 for ticker in prices.columns}

        longs = _eligible(SIN_COMPANIES, close)
        shorts = _eligible(COMPARABLE_COMPANIES, close)
        if len(longs) < MIN_STOCKS or len(shorts) < MIN_STOCKS:
            return target

        for ticker in longs:
            target[ticker] = LEG_GROSS / len(longs)
        for ticker in shorts:
            target[ticker] = -LEG_GROSS / len(shorts)
        return target
