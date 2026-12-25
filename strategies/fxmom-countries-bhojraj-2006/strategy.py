"""Currency momentum as a contrarian signal for country equity ETFs.

Paper: Bhojraj, S. and Swaminathan, B. (2006), "Macromomentum: Returns
Predictability in International Equity Indices", The Journal of Business.
doi:10.1086/497416

Rules (meta.json "rules"):
1. Traded ETF and its signal currency: SPY (US dollar), EWJ (JPY=X),
   EWU (GBPUSD=X), EZU (EURUSD=X), EWL (CHF=X), EWD (SEK=X), EWA (AUDUSD=X),
   ENZL (NZDUSD=X), EWC (CAD=X), EWH (HKD=X), EWS (SGD=X), EWM (MYR=X),
   EWY (KRW=X), EWT (TWD=X), THD (THB=X), EIDO (IDR=X), EPHE (PHP=X),
   INDA (INR=X), MCHI (CNY=X), EWW (MXN=X), EWZ (BRL=X), ECH (CLP=X),
   EZA (ZAR=X), TUR (TRY=X), EPOL (PLN=X), EIS (ILS=X).
2. Express every currency as US dollars per unit of local currency. GBPUSD=X,
   EURUSD=X, AUDUSD=X and NZDUSD=X are used as quoted. All other =X series are
   quoted as local currency per dollar and are inverted (1 / price). The US
   dollar has a constant value of 1, so SPY's currency change is always 0.
3. A currency's month-end value is the median of its last 5 available daily
   values in that calendar month.
4. Signal at a month-end: the month-end value divided by the month-end value six
   months earlier, minus 1.
5. Cohort formed at a month-end: take the countries that have both a currency
   signal and an ETF price on that date (N of them) and rank them by currency
   change, breaking ties by ticker in alphabetical order. With
   K = floor(0.3 * N + 0.5), the K countries with the lowest change get +1/K
   each and the K with the highest change get -1/K each. All others get 0.
6. Six-month holding with overlapping cohorts: each ETF's target weight is the
   simple average of its weights in the six cohorts formed at the current
   month-end and the five before it.
7. Rebalanced to these targets monthly. Gross exposure is at most 200% with no
   further scaling. Exchange-rate series always have weight 0. Unused capital
   stays in cash.

Implementation notes
* Currency values are inverted first and then the median is taken. Missing and
  non-positive quotes are ignored. Nothing is carried across months.
* An ETF "has a price on that date" if it has one on the last session of the
  cohort's month.
* All weights are zero until all six cohorts can be formed. A cohort with fewer
  than 6 eligible countries counts as not formable.
* The latest row is treated as the current month-end. This also applies to the
  engine's forced initial decision, which is not a month-end.
* The six cohorts use 12 month-ends; lookback = 280 sessions covers them.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# Traded ETF -> signal currency series (None = US dollar).
ETF_CURRENCY = {
    "SPY": None,
    "EWJ": "JPY=X",
    "EWU": "GBPUSD=X",
    "EZU": "EURUSD=X",
    "EWL": "CHF=X",
    "EWD": "SEK=X",
    "EWA": "AUDUSD=X",
    "ENZL": "NZDUSD=X",
    "EWC": "CAD=X",
    "EWH": "HKD=X",
    "EWS": "SGD=X",
    "EWM": "MYR=X",
    "EWY": "KRW=X",
    "EWT": "TWD=X",
    "THD": "THB=X",
    "EIDO": "IDR=X",
    "EPHE": "PHP=X",
    "INDA": "INR=X",
    "MCHI": "CNY=X",
    "EWW": "MXN=X",
    "EWZ": "BRL=X",
    "ECH": "CLP=X",
    "EZA": "ZAR=X",
    "TUR": "TRY=X",
    "EPOL": "PLN=X",
    "EIS": "ILS=X",
}
QUOTED_IN_USD = ("GBPUSD=X", "EURUSD=X", "AUDUSD=X", "NZDUSD=X")

MEDIAN_VALUES = 5
FORMATION_MONTHS = 6
HOLDING_MONTHS = 6
TAIL_FRACTION = 0.3
MIN_COUNTRIES = 6
MONTHS_NEEDED = FORMATION_MONTHS + HOLDING_MONTHS


def _currency_values(prices: pd.DataFrame) -> pd.DataFrame:
    """Month-end value in US dollars of each ETF's currency (rows: months)."""
    months = prices.index.to_period("M")
    values = {}
    for etf, series in ETF_CURRENCY.items():
        if series is None:
            values[etf] = pd.Series(1.0, index=months.unique())
            continue
        quote = prices[series].where(prices[series] > 0.0)
        usd = quote if series in QUOTED_IN_USD else 1.0 / quote
        usd = usd.dropna()
        recent = usd.groupby(usd.index.to_period("M")).tail(MEDIAN_VALUES)
        values[etf] = recent.groupby(recent.index.to_period("M")).median()
    return pd.DataFrame(values)


def _cohort(change: pd.Series, close: pd.Series) -> dict[str, float] | None:
    """Long the weakest currencies, short the strongest; None if not formable."""
    ranked = sorted(
        (float(change[etf]), etf)
        for etf in ETF_CURRENCY
        if pd.notna(change[etf]) and pd.notna(close[etf])
    )
    count = len(ranked)
    if count < MIN_COUNTRIES:
        return None
    k = math.floor(TAIL_FRACTION * count + 0.5)
    cohort = {etf: 1.0 / k for _, etf in ranked[:k]}
    cohort.update({etf: -1.0 / k for _, etf in ranked[-k:]})
    return cohort


class Strategy(BaseStrategy):
    universe = list(ETF_CURRENCY) + [s for s in ETF_CURRENCY.values() if s is not None]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        wanted = pd.period_range(end=months[-1], periods=MONTHS_NEEDED, freq="M")

        values = _currency_values(prices).reindex(wanted)
        change = values / values.shift(FORMATION_MONTHS) - 1.0

        # ETF prices on the last session of each month (NaN stays NaN).
        closes = prices[list(ETF_CURRENCY)].groupby(months).tail(1)
        closes.index = closes.index.to_period("M")
        closes = closes.reindex(wanted)

        flat = {ticker: 0.0 for ticker in self.universe}
        totals = {etf: 0.0 for etf in ETF_CURRENCY}
        for month in wanted[-HOLDING_MONTHS:]:
            cohort = _cohort(change.loc[month], closes.loc[month])
            if cohort is None:
                return flat
            for etf, weight in cohort.items():
                totals[etf] += weight

        targets = {etf: total / HOLDING_MONTHS for etf, total in totals.items()}
        return {**flat, **targets}
