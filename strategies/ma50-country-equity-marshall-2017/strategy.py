"""50-day moving average rule on ten developed country equity markets.

Paper: Marshall, B. R., Nguyen, N. H. and Visaltanachoti, N. (2017), "Time series
momentum and moving average trading rules", Quantitative Finance 17(3).
doi:10.1080/14697688.2016.1205209

Rules (meta.json "rules"):
1. The portfolio has ten equal slices of 10%, one per country (equal weighting is
   our choice). Each country has a signal index and a traded ETF: Australia ^AXJO
   and EWA; Canada ^GSPTSE and EWC; France ^FCHI and EWQ; Germany ^GDAXI and EWG;
   Italy FTSEMIB.MI and EWI; Japan ^N225 and EWJ; Netherlands ^AEX and EWN;
   Sweden ^OMX and EWD; Switzerland ^SSMI and EWL; United Kingdom ^FTSE and EWU.
   The index tickers are signal-only and always have weight 0.
2. Every session, for each country, take the latest 50 daily closes of its
   local-currency index up to and including the decision date, and compute their
   simple average. The country has a buy signal if the latest close is strictly
   above this average. It has no buy signal if the close is at or below it.
3. A country with a buy signal has its 10% slice in its ETF. A country without one
   has its 10% slice in BIL (Treasury bills). There are no short positions and no
   leverage. Each market is expected to be out of equities roughly 35-45% of the
   time.
4. Signals are checked daily and trades execute at the next session's close.
   Targets are sent only when at least one country's signal differs from the
   previous session's (and on the first decision). At that point all slices are
   reset to 10%. On other days nothing is traded (our choice).

Implementation notes
* The 50 closes are the last 50 non-missing values of the index, so local holidays
  do not break the window. Values already forward-filled are used as they are. The
  latest close is the last non-missing value.
* A country has no buy signal if its index has fewer than 50 values in the window,
  or none in the last 10 sessions.
* The previous session's signals are recomputed from the price history without the
  decision date's row.
* The first decision is recognised by there being no positions held.
* lookback = 80 sessions leaves room for the 51 sessions needed plus missing values.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# (signal index, traded ETF), one pair per country
COUNTRIES = (
    ("^AXJO", "EWA"),
    ("^GSPTSE", "EWC"),
    ("^FCHI", "EWQ"),
    ("^GDAXI", "EWG"),
    ("FTSEMIB.MI", "EWI"),
    ("^N225", "EWJ"),
    ("^AEX", "EWN"),
    ("^OMX", "EWD"),
    ("^SSMI", "EWL"),
    ("^FTSE", "EWU"),
)
CASH = "BIL"
SMA_DAYS = 50
STALE_SESSIONS = 10
SLICE = 0.10


def buy_signal(index: pd.Series) -> bool:
    """True if the latest close is strictly above the average of the last 50 closes."""
    if index.iloc[-STALE_SESSIONS:].isna().all():
        return False
    closes = index.dropna()
    if len(closes) < SMA_DAYS:
        return False
    return bool(closes.iloc[-1] > closes.iloc[-SMA_DAYS:].mean())


class Strategy(BaseStrategy):
    universe = [
        "EWA", "EWC", "EWQ", "EWG", "EWI", "EWJ", "EWN", "EWD", "EWL", "EWU", "BIL",
        "^AXJO", "^GSPTSE", "^FCHI", "^GDAXI", "FTSEMIB.MI", "^N225", "^AEX", "^OMX", "^SSMI", "^FTSE",
    ]
    rebalance = "D"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = [buy_signal(prices[index]) for index, _ in COUNTRIES]
        if ctx.holdings:
            previous = [buy_signal(prices[index].iloc[:-1]) for index, _ in COUNTRIES]
            if today == previous:
                return None

        target = {ticker: 0.0 for ticker in self.universe}
        for (_, etf), buy in zip(COUNTRIES, today):
            if buy:
                target[etf] = SLICE
        target[CASH] = SLICE * today.count(False)
        return target
