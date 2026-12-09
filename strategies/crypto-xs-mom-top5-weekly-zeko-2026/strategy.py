"""Weekly top-5 crypto cross-sectional momentum rotation.

Paper: Zeko, V. (2026), "Building the Bar Before the Model: A Pre-Registered
Evaluation of a Retail Crypto Strategy", Zenodo. doi:10.5281/zenodo.24807842

Rules (meta.json "rules"):
1. Universe: the 26 listed crypto pairs on the 24/7 crypto calendar, where
   every UTC day is a session.
2. Rebalance on the last session of each calendar week.
3. On each rebalance date, compute each coin's trailing 30-day return as
   close(t) / close(t-30) - 1, where t-30 is 30 calendar-day sessions earlier.
4. Only coins with valid, non-missing closes at both t and t-30 are eligible.
5. Rank the eligible coins by this return and select the 5 highest.
6. Give each selected coin a weight of +20% of NAV. All other coins get 0. The
   portfolio is long-only and fully invested, with gross exposure 1.0.
7. If fewer than 5 coins are eligible, split 100% equally among all eligible
   coins. If none are eligible, hold cash.
8. Hold the weights unchanged until the next weekly rebalance.

Implementation notes
* Crypto calendar: one row per UTC day, so t-30 is the row 30 rows before the
  last one (lookback = 31 rows). rebalance = "W" calls weights on Sundays (the
  last session of the crypto week); holdings drift between rebalances (rule 8).
  The engine's one forced initial decision is usually not a Sunday; the same
  rule is applied there.
* "Valid" closes means finite and, for close(t-30), strictly positive so the
  return is defined. If the window is shorter than 31 rows, no coin has a
  close at t-30, so the portfolio holds cash.
* Ties in the 30-day return are broken by ticker name (ascending) so the
  selection is deterministic.
* The universe matches meta.instruments exactly (all 26 coins). The extraction
  note suggested dropping coins with short Yahoo history; that would require
  changing meta.instruments, so it is left to the data_coverage check.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_DAYS = 30
TOP_N = 5


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD", "XEM-USD",
        "QTUM-USD", "BAT-USD", "ZRX-USD", "DGB-USD", "ICX-USD", "LSK-USD",
        "DCR-USD", "XTZ-USD",
    ]
    rebalance = "W"
    lookback = MOM_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_DAYS + 1:
            return {}
        now = prices.iloc[-1]
        past = prices.iloc[-1 - MOM_DAYS]

        returns: list[tuple[str, float]] = []
        for ticker in self.universe:
            if ticker not in prices.columns:
                continue
            p_now = float(now[ticker])
            p_past = float(past[ticker])
            if not (math.isfinite(p_now) and math.isfinite(p_past)) or p_past <= 0.0:
                continue
            returns.append((ticker, p_now / p_past - 1.0))

        if not returns:
            return {}
        ranked = sorted(returns, key=lambda tr: (-tr[1], tr[0]))
        selected = [t for t, _ in ranked[:TOP_N]]
        w = 1.0 / len(selected)
        return {t: w for t in selected}
