"""Value spread timing of country equity strategies.

Paper: Zaremba, A. and Umutlu, M. (2018), "Strategies can be expensive too!
The value spread and asset allocation in global equity markets", Applied
Economics. doi:10.1080/00036846.2018.1489523

Rules (meta.json "rules"):
1. Universe: the 18 country ETFs. Decide at each month-end using month-end
   adjusted closes; the code needs about 31 months of history before the first
   decision.
2. Value proxy per country (price-only stand-in for book-to-market): V = minus
   the total return over the last 30 months, excluding the most recent month
   (price at month-end t-1 divided by price at month-end t-30, minus 1). A
   higher V means cheaper.
3. Four candidate strategies, each ranking the countries by a signal:
   S1 = 12-1 month momentum (return from t-12 to t-1, high = long);
   S2 = 6-1 month momentum (t-6 to t-1, high = long);
   S3 = 1-month reversal (last month's return, low = long);
   S4 = 3-month reversal (return over the last 3 months, low = long).
4. For each strategy, the long leg is the top third of countries by signal
   (6 countries) and the short leg is the bottom third (6 countries). Its value
   spread is the mean V of the long leg minus the mean V of the short leg.
5. Rank the four strategies by value spread. Take the strategy with the widest
   spread (Strategy A) and the one with the narrowest spread (Strategy B). Ties
   are broken by lower strategy number.
6. Target weights: for Strategy A, +1/12 on each long-leg country and -1/12 on
   each short-leg country. For Strategy B, the same legs with opposite signs.
   Add the weights per country, so countries held by both strategies net out.
   Gross exposure is at most 2 and the strategy is roughly market neutral.
7. Hold until the next month-end, then recompute everything.

Implementation notes
* Month-end prices are the last close of each calendar month in the window;
  the decision date's close is the latest row and stands for month-end t
  (also at the engine's forced first decision, which is not a month-end).
  Row -1 is t, row -2 is t-1, row -(k+1) is t-k.
* A country is used only if it has finite, positive month-end prices at
  t, t-1, t-3, t-6, t-12 and t-30. Leg size is n // 3 of the valid countries
  (6 with all 18) and each leg weight is 1 / (2 * leg size) (1/12 with 18),
  so each strategy has gross exposure 1.
* With fewer than 31 month-ends the decision is skipped (return None, keep
  positions). With fewer than 3 valid countries the portfolio is flat.
* Ranking ties within a signal are broken by ticker name (alphabetical).
* If all four spreads are equal, A and B are both S1 and the weights net to 0.
* lookback = 700 sessions (about 33 months) holds at least 31 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_MONTHS = 31          # month-ends needed: t and t-30
VALUE_FAR = 30         # V uses t-1 vs t-30
NEEDED_LAGS = (0, 1, 3, 6, 12, 30)


class Strategy(BaseStrategy):
    universe = ["EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWY", "EWT",
                "EWZ", "EWW", "EWQ", "EWI", "EWP", "EWL", "EWD", "EWN", "EWM"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        me = prices.groupby(prices.index.to_period("M")).last()
        if len(me) < N_MONTHS:
            return None

        def px(ticker: str, lag: int) -> float:
            return float(me[ticker].iloc[-1 - lag])

        valid = []
        for t in self.universe:
            vals = [px(t, lag) for lag in NEEDED_LAGS]
            if all(math.isfinite(v) and v > 0.0 for v in vals):
                valid.append(t)
        k = len(valid) // 3
        if k == 0:
            return {t: 0.0 for t in self.universe}

        value = {t: -(px(t, 1) / px(t, VALUE_FAR) - 1.0) for t in valid}
        # (signal, high_is_long) for S1..S4
        signals = [
            ({t: px(t, 1) / px(t, 12) - 1.0 for t in valid}, True),
            ({t: px(t, 1) / px(t, 6) - 1.0 for t in valid}, True),
            ({t: px(t, 0) / px(t, 1) - 1.0 for t in valid}, False),
            ({t: px(t, 0) / px(t, 3) - 1.0 for t in valid}, False),
        ]

        legs = []
        spreads = []
        for sig, high_long in signals:
            sign = -1.0 if high_long else 1.0
            order = sorted(valid, key=lambda t: (sign * sig[t], t))
            long_leg, short_leg = order[:k], order[-k:]
            legs.append((long_leg, short_leg))
            spreads.append(sum(value[t] for t in long_leg) / k
                           - sum(value[t] for t in short_leg) / k)

        a = max(range(4), key=lambda i: (spreads[i], -i))
        b = min(range(4), key=lambda i: (spreads[i], i))

        w = 1.0 / (2.0 * k)
        out = {t: 0.0 for t in self.universe}
        for idx, sgn in ((a, 1.0), (b, -1.0)):
            long_leg, short_leg = legs[idx]
            for t in long_leg:
                out[t] += sgn * w
            for t in short_leg:
                out[t] -= sgn * w
        return {t: float(v) for t, v in out.items()}
