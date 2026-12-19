"""Cross-sectional stock momentum long-short on point-in-time S&P 500 members.

Paper: Cremers, M. and Pareek, A. (2016), "Short-Term Trading and Stock Return
Anomalies: Momentum, Reversal, and Share Issuance", Review of Finance 20(4).
doi:10.1093/rof/rfu029

Rules (meta.json "rules"):
1. Universe: members of the S&P 500 on each decision date (point-in-time), using
   adjusted daily closes.
2. At each month-end session, compute each stock's formation return as
   close(t-21 sessions) / close(t-252 sessions) - 1. This is the roughly
   12-month return skipping the most recent month. Drop stocks without enough
   history or with missing prices.
3. Rank the remaining stocks by this return. Go long the top decile (highest
   returns) with equal weights summing to +0.5. Go short the bottom decile with
   equal weights summing to -0.5. Gross exposure is 1.0 and net exposure is 0.
4. All other stocks get weight 0. Rebalance fully at each month-end, with
   execution at the next session's close per the engine.
5. The position is not out of the market in any period. It is always long-short.

Implementation notes
* Positional offsets from the decision date t (the last row): close(t-21) is
  ``prices.iloc[-22]`` and close(t-252) is ``prices.iloc[-253]``. lookback = 260
  leaves room for these rows.
* "Enough history / missing prices" is read in the simplest way: a stock is kept
  only if both of those closes are finite and positive (and it has a price on t,
  which the engine guarantees for every column). Gaps between the two dates are
  not checked.
* Decile size is max(1, floor(n / 10)) for n valid stocks. Ties are broken
  deterministically by ticker (ascending return, then ticker).
* If fewer than 30 stocks have valid data (or the window is shorter than 253
  rows), no positions are held. This is a data-safety fallback from the
  extraction notes and should not occur with the S&P 500 universe; otherwise the
  portfolio is always long-short as rule 5 states.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with t = that session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21            # sessions skipped at the end of the formation window
FORMATION = 252      # sessions back to the start of the formation window
LEG_WEIGHT = 0.5     # each leg's total absolute weight
MIN_STOCKS = 30      # fewer valid stocks than this -> no positions


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        recent = prices.iloc[-(SKIP + 1)]
        start = prices.iloc[-(FORMATION + 1)]
        last = prices.iloc[-1]

        scored: list[tuple[float, str]] = []
        for ticker in prices.columns:
            a = float(start[ticker])
            b = float(recent[ticker])
            c = float(last[ticker])
            if not (math.isfinite(a) and math.isfinite(b) and math.isfinite(c)):
                continue
            if a <= 0.0 or b <= 0.0:
                continue
            ret = b / a - 1.0
            if math.isfinite(ret):
                scored.append((ret, str(ticker)))

        n = len(scored)
        if n < MIN_STOCKS:
            return {}
        k = max(1, n // 10)
        ranked = sorted(scored)  # ascending return, ties by ticker
        losers = [t for _, t in ranked[:k]]
        winners = [t for _, t in ranked[-k:]]

        out: dict[str, float] = {}
        for t in winners:
            out[t] = LEG_WEIGHT / k
        for t in losers:
            out[t] = -LEG_WEIGHT / k
        return out
