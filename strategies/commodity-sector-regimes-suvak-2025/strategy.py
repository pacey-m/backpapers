"""Dollar and inflation regime timing on commodity sectors.

Paper: Suvak, C., Johnson, M., Bhansali, V., Chang, L. and Holdom, J. (2025),
"Mining Gold for Regimes", The Journal of Alternative Investments.
doi:10.3905/jai.2025.1.242

Rules (meta.json "rules"):
1. Traded ETFs are DBE, DBB and DBA. Each has a fixed slice of one third of NAV.
   UUP, DBC, TIP and IEF are used only for signals and always have weight 0.
2. Decide at the last session of each month, using adjusted daily closes up to
   and including that day.
3. Month-end series: take the last close of each calendar month. A 10-month
   average is the simple mean of the current month-end value and the nine before
   it.
4. Correlations: for each traded ETF, compute the Pearson correlation of its
   simple daily returns with those of UUP, and separately with those of DBC,
   over the last 252 daily returns ending on the decision date.
5. Dollar regime is active for an ETF if both hold: its correlation with UUP is
   below 0, and the current month-end close of UUP is below UUP's 10-month
   average.
6. Inflation regime is active for an ETF if both hold: its correlation with DBC
   is above 0, and the current month-end value of the ratio TIP close / IEF
   close is above that ratio's 10-month average.
7. If either regime is active for an ETF, set its weight to 1/3; otherwise set
   it to 0. The unused share stays in cash and is not redistributed to the other
   ETFs.
8. If there is not yet enough history (10 month-ends and 252 daily returns),
   hold cash. The portfolio is long-only, with gross exposure of at most 1.

Implementation notes
* Returns for each correlation are computed on the rows where both the ETF and
  the signal series have prices.
* The TIP/IEF ratio is computed on daily closes and then sampled at month-ends.
* All comparisons are strict: equality (or an undefined value) means the
  condition is not met.
* The engine's one forced initial decision, two sessions before the reporting
  start, is not a month-end; there the latest value stands in for the current
  month-end value.
* lookback = 260 sessions covers the 253 closes needed for 252 returns and more
  than 10 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["DBE", "DBB", "DBA"]
DOLLAR = "UUP"
COMMODITIES = "DBC"
INFLATION_LINKED = "TIP"
NOMINAL = "IEF"
SMA_MONTHS = 10
CORR_WINDOW = 252
SLICE = 1.0 / 3.0


def month_end_and_average(series: pd.Series) -> tuple[float, float] | None:
    """Current month-end value and its 10-month average, or None if too short."""
    daily = series.dropna()
    monthly = daily.groupby(daily.index.to_period("M")).last()
    if len(monthly) < SMA_MONTHS:
        return None
    return float(monthly.iloc[-1]), float(monthly.iloc[-SMA_MONTHS:].mean())


def correlation(prices: pd.DataFrame, etf: str, signal: str) -> float | None:
    """Correlation of the last 252 daily returns, or None if too short."""
    pair = prices[[etf, signal]].dropna()
    returns = pair.pct_change().dropna()
    if len(returns) < CORR_WINDOW:
        return None
    recent = returns.iloc[-CORR_WINDOW:]
    return float(recent[etf].corr(recent[signal]))


class Strategy(BaseStrategy):
    universe = ["DBE", "DBB", "DBA", "UUP", "DBC", "TIP", "IEF"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        dollar = month_end_and_average(prices[DOLLAR])
        inflation = month_end_and_average(prices[INFLATION_LINKED] / prices[NOMINAL])
        if dollar is None or inflation is None:
            return target

        dollar_falling = dollar[0] < dollar[1]
        inflation_rising = inflation[0] > inflation[1]

        for etf in TRADED:
            corr_dollar = correlation(prices, etf, DOLLAR)
            corr_commodities = correlation(prices, etf, COMMODITIES)
            if corr_dollar is None or corr_commodities is None:
                continue
            dollar_regime = corr_dollar < 0.0 and dollar_falling
            inflation_regime = corr_commodities > 0.0 and inflation_rising
            if dollar_regime or inflation_regime:
                target[etf] = SLICE

        return target
