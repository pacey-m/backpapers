"""Variance-managed long-only momentum on futures.

Paper: Shah, M. (2026), "A Simulation Gate Fails for Variance-Managed Long-Only
Momentum on NSE Data", Zenodo. doi:10.5281/zenodo.25047508
(The paper tests Indian shares; this applies its rule to CME futures.)

Rules (meta.json "rules"):
1. At the last session of each month, consider the 40 listed futures markets,
   using daily returns of the back-adjusted front contract. This futures set
   replaces the paper's 300 most-traded Indian shares (our choice).
2. A market is eligible if it has at least 200 valid daily returns and no daily
   return beyond plus or minus 40%, both counted over the last 252 sessions (the
   window is our choice). It also needs month-end prices for the momentum
   calculation.
3. Momentum is the 12-1 return: the month-end price one month before the
   decision date divided by the month-end price twelve months before it, minus 1.
   Rank the eligible markets by it and take the top 20 (all of them if fewer are
   eligible) in equal weights (equal weighting is our choice). This is the
   unmanaged book, refreshed every month-end.
4. Rebuild the unmanaged book's daily returns within the price history: the
   return on each session is the simple average of the daily returns of the
   markets selected at the latest earlier month-end (no costs; our choice). The
   volatility estimate is the standard deviation of the last 126 of these daily
   returns, annualised with the square root of 252.
5. The volatility target is the median of all 126-session volatility estimates
   that can be computed from the history available on the decision date (up to
   about 700 sessions). This replaces the paper's fixed median over its
   2006-2010 design period (our choice).
6. The target exposure is the volatility target divided by the current
   volatility estimate, limited to between 0.25 and 1.
7. The new target exposure replaces the held one only if the two differ by at
   least 0.20, or if the target equals 1. Otherwise the held exposure is kept.
   So a cut smaller than 0.20 is not made, but a return to full exposure always
   is.
8. Each selected market gets a notional weight of the held exposure divided by
   the number selected. All other markets get zero, and the unused share stays
   in cash earning nothing.

Implementation notes
* Month-end rows are the last session of each calendar month in the window; the
  decision date is the current month-end. (On the engine's forced initial
  decision, which need not be a month-end, the latest close stands in for it.)
* A past month-end needs 12 earlier month-ends in the window to select a book.
  If fewer than 252 sessions precede it, the eligibility filters use what
  exists (still requiring 200 valid returns).
* Non-finite daily returns are treated as missing and skipped in the book's
  average. Momentum ties are broken by ticker name.
* The held exposure is not stored: it is replayed over every month-end in the
  window that has a volatility estimate, starting from 1 and using the current
  decision date's volatility target.
* Without any volatility estimate the exposure is 1. With no eligible market
  all weights are zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FILTER_WINDOW = 252
MIN_RETURNS = 200
MAX_DAILY_MOVE = 0.40
MOM_LONG = 12
MOM_SKIP = 1
TOP_N = 20
VOL_WINDOW = 126
ANNUALISATION = 252.0
MIN_EXPOSURE = 0.25
MAX_EXPOSURE = 1.0
BAND = 0.20
TOLERANCE = 1e-9


def select_book(momentum: pd.Series, valid: pd.Series, extreme: pd.Series) -> list[str]:
    """Top eligible markets by momentum, ties broken by ticker."""
    eligible = (valid >= MIN_RETURNS) & (extreme == 0) & np.isfinite(momentum)
    ranked = (-momentum[eligible]).sort_index().sort_values(kind="stable")
    return list(ranked.index[:TOP_N])


def held_exposure(month_end_vol: pd.Series, vol_target: float) -> float:
    """Replay the exposure band over past month-ends, starting fully invested."""
    held = MAX_EXPOSURE
    for vol in month_end_vol:
        if vol > 0.0:
            target = min(max(vol_target / vol, MIN_EXPOSURE), MAX_EXPOSURE)
        else:
            target = MAX_EXPOSURE
        if target >= MAX_EXPOSURE or abs(target - held) >= BAND - TOLERANCE:
            held = target
    return float(held)


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n_rows = len(prices)
        returns = prices / prices.shift(1) - 1.0
        returns = returns.where(np.isfinite(returns))
        valid = returns.notna().astype(float).rolling(FILTER_WINDOW, min_periods=1).sum()
        extreme = (returns.abs() > MAX_DAILY_MOVE).astype(float).rolling(
            FILTER_WINDOW, min_periods=1
        ).sum()

        months = prices.index.to_period("M")
        month_ends = np.append(np.flatnonzero(months[:-1] != months[1:]), n_rows - 1)

        book = np.full(n_rows, np.nan)
        selected: list[str] = []
        for j in range(MOM_LONG, len(month_ends)):
            row = month_ends[j]
            momentum = (
                prices.iloc[month_ends[j - MOM_SKIP]] / prices.iloc[month_ends[j - MOM_LONG]] - 1.0
            )
            selected = select_book(momentum, valid.iloc[row], extreme.iloc[row])
            # This selection earns returns from the next session to the next month-end.
            end = month_ends[j + 1] + 1 if j + 1 < len(month_ends) else n_rows
            if selected and row + 1 < end:
                book[row + 1:end] = returns.iloc[row + 1:end][selected].mean(axis=1).to_numpy()

        if not selected:
            return {t: 0.0 for t in self.universe}

        book_returns = pd.Series(book, index=prices.index).dropna()
        vol = (book_returns.rolling(VOL_WINDOW).std() * np.sqrt(ANNUALISATION)).dropna()

        exposure = MAX_EXPOSURE
        if len(vol) > 0:
            vol_target = float(vol.median())
            month_end_vol = vol.reindex(prices.index[month_ends]).dropna()
            exposure = held_exposure(month_end_vol, vol_target)

        weight = exposure / len(selected)
        return {t: (float(weight) if t in selected else 0.0) for t in self.universe}
