"""Trend-driven global tactical asset allocation (futures).

Paper: Guilleminot, B., Ohana, J.-J. and Ohana, S. (2014), "Practical
Applications of Risk-versus Trend-Driven Global Tactical Asset Allocation",
Practical Applications. doi:10.3905/pa.2014.2.2.081

Rules (meta.json "rules"):
1. Universe in three asset classes. Equities: ES=F, NQ=F, RTY=F. Bonds: ZF=F,
   ZN=F, ZB=F. Commodities: CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F,
   LE=F, KT=F, YO=F.
2. Rebalance on the last session of each month.
3. Trend signal for each future: the return from the month-end close 12 months
   earlier to the current month-end close (current close / earlier close - 1, on
   the back-adjusted series). The signal s is +1 if the return is positive, -1
   if it is negative and 0 if it is exactly zero.
4. Volatility sigma for each future: the sample standard deviation of its last
   60 daily returns up to and including the decision date, multiplied by the
   square root of 252.
5. A future is eligible if it has both a month-end close 12 months earlier and
   60 daily returns, with sigma above zero. N is the number of eligible futures
   in its asset class.
6. Raw weight of each eligible future: s * (1/3) * (1/N) * (0.20 / sigma). Each
   asset class thus has one third of the budget, split equally among its markets
   and scaled by inverse volatility. A class with no eligible market is left
   empty and its budget is not reassigned.
7. If the sum of absolute weights exceeds 2.0, multiply all weights by 2.0
   divided by that sum. Otherwise leave them unchanged (no scaling up).
8. Ineligible futures have zero weight. Positions are held until the next
   month-end.

Implementation notes
* Daily returns and month-end closes use each future's own non-missing closes.
  A month-end close is the last close of a calendar month; "12 months earlier"
  is the calendar month 12 before the decision date's month.
* The current close is the decision date's close. If it is missing, the latest
  close from the previous 5 sessions stands in; a market with no price in that
  span is ineligible.
* The engine's forced initial decision need not be a month-end; there the latest
  close stands in for the current month-end close.
* lookback = 280 sessions always reaches the month-end 12 months earlier, also
  from a decision date in the middle of a month.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ASSET_CLASSES = (
    ("ES=F", "NQ=F", "RTY=F"),
    ("ZF=F", "ZN=F", "ZB=F"),
    ("CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F", "KT=F", "YO=F"),
)
TREND_MONTHS = 12
VOL_WINDOW = 60
ANNUALISATION = 252.0
VOL_SCALE = 0.20
CLASS_BUDGET = 1.0 / 3.0
MAX_GROSS = 2.0
MAX_STALE = 5


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F",
        "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F", "KT=F", "YO=F",
    ]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        earlier_month = ctx.date.to_period("M") - TREND_MONTHS
        weights = {ticker: 0.0 for ticker in self.universe}

        for members in ASSET_CLASSES:
            eligible: dict[str, tuple[float, float]] = {}
            for ticker in members:
                stats = self._signal_and_vol(prices[ticker], earlier_month)
                if stats is not None:
                    eligible[ticker] = stats
            for ticker, (signal, sigma) in eligible.items():
                weights[ticker] = signal * CLASS_BUDGET / len(eligible) * VOL_SCALE / sigma

        gross = sum(abs(w) for w in weights.values())
        if gross > MAX_GROSS:
            weights = {ticker: w * MAX_GROSS / gross for ticker, w in weights.items()}
        return weights

    def _signal_and_vol(
        self, column: pd.Series, earlier_month: pd.Period
    ) -> tuple[float, float] | None:
        """(trend signal, annualised volatility), or None if the future is ineligible."""
        if column.iloc[-(MAX_STALE + 1):].isna().all():
            return None
        closes = column.dropna()

        month_end = closes.groupby(closes.index.to_period("M")).last()
        if earlier_month not in month_end.index:
            return None

        returns = closes.pct_change().dropna()
        if len(returns) < VOL_WINDOW:
            return None
        sigma = float(returns.iloc[-VOL_WINDOW:].std(ddof=1)) * math.sqrt(ANNUALISATION)
        if not math.isfinite(sigma) or sigma <= 0.0:
            return None

        trend = float(closes.iloc[-1] / month_end[earlier_month] - 1.0)
        signal = 1.0 if trend > 0.0 else -1.0 if trend < 0.0 else 0.0
        return signal, sigma
