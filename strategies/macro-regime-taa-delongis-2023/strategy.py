"""Business-cycle regime timing of equity, credit and term premia.

Paper: de Longis, A. and Ellis, D. (2023), "Practical Applications of Tactical
Asset Allocation, Risk Premia, and the Business Cycle: A Macro Regime Approach",
Practical Applications. doi:10.3905/pa.2023.pa556

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes up to
   and including that day.
2. Growth level (stand-in for leading economic indicators): form three log price
   ratios, log(XLY/XLP), log(XLI/XLU) and log(DBB/GLD). Take each ratio at the
   last 24 month-end sessions, including the current one. Compute its z-score:
   the current value minus the mean of those 24 values, divided by their sample
   standard deviation.
3. Average the three z-scores. If the average is above 0, growth is 'above
   trend'; otherwise it is 'below trend'.
4. Global risk appetite: for each of SPY, EFA, EEM, HYG, DBC, IEF and TLT,
   compute daily simple returns. Divide each asset's returns over the last 63
   sessions by the sample standard deviation of its last 252 daily returns.
5. On each of those 63 days, take the equal-weighted mean of the scaled returns
   of the risky group (SPY, EFA, EEM, HYG, DBC) minus the equal-weighted mean of
   the safe group (IEF, TLT). Sum this difference over the 63 days. If the sum is
   above 0, risk appetite is 'improving'; otherwise it is 'deteriorating'.
6. Phases: Recovery = below trend and improving. Expansion = above trend and
   improving. Slowdown = above trend and deteriorating. Contraction = below
   trend and deteriorating.
7. Set the scores (equity, credit, term) by phase: Recovery (+1, +1, -1);
   Expansion (+1, +0.5, -0.5); Slowdown (-0.5, -0.5, +0.5); Contraction
   (-1, -1, +1).
8. Equity premium position: weight +0.30 x equity score in ACWI and -0.30 x
   equity score in IEF.
9. Credit premium position: weight +0.20 x credit score in HYG and -0.20 x
   credit score in IEF.
10. Term premium position: weight +0.25 x term score in TLT and -0.25 x term
    score in SHY.
11. Add the three positions together, netting the two IEF legs. All signal-only
    ETFs (SPY, EFA, EEM, DBC, XLY, XLP, XLI, XLU, DBB, GLD) have weight 0. Gross
    exposure is at most 1.5 and the rest of the capital is left in uninvested
    cash. Hold until the next month-end.

Implementation notes
* Month-end values are the last close of each calendar month in the window, so
  the decision date is the 24th (current) value. At the engine's forced initial
  decision, which is not a month-end, the latest close stands in for it.
* Risk-appetite returns are computed on rows where all seven of those ETFs have
  prices.
* All weights are zero if there are fewer than 24 month-ends, or fewer than 253
  daily prices for any signal ETF, or a signal cannot be computed (zero or
  missing standard deviation).
* Weights are reset to target at every month-end, even if the phase is unchanged.
* lookback = 520 sessions always covers 24 calendar months.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROWTH_PAIRS = [("XLY", "XLP"), ("XLI", "XLU"), ("DBB", "GLD")]
GROWTH_MONTHS = 24

RISKY = ["SPY", "EFA", "EEM", "HYG", "DBC"]
SAFE = ["IEF", "TLT"]
MOMENTUM_DAYS = 63
VOL_DAYS = 252

SIGNAL_ETFS = RISKY + SAFE + ["XLY", "XLP", "XLI", "XLU", "DBB", "GLD"]

# (above trend, improving) -> (equity, credit, term) scores
SCORES = {
    (False, True): (1.0, 1.0, -1.0),     # Recovery
    (True, True): (1.0, 0.5, -0.5),      # Expansion
    (True, False): (-0.5, -0.5, 0.5),    # Slowdown
    (False, False): (-1.0, -1.0, 1.0),   # Contraction
}

EQUITY_SIZE = 0.30
CREDIT_SIZE = 0.20
TERM_SIZE = 0.25


class Strategy(BaseStrategy):
    universe = [
        "ACWI", "HYG", "IEF", "TLT", "SHY", "SPY", "EFA", "EEM",
        "DBC", "XLY", "XLP", "XLI", "XLU", "DBB", "GLD",
    ]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if any(int(prices[t].count()) < VOL_DAYS + 1 for t in SIGNAL_ETFS):
            return flat

        growth = self._growth_score(prices)
        appetite = self._risk_appetite(prices)
        if growth is None or appetite is None:
            return flat

        equity, credit, term = SCORES[(growth > 0.0, appetite > 0.0)]

        target = dict(flat)
        target["ACWI"] = EQUITY_SIZE * equity
        target["HYG"] = CREDIT_SIZE * credit
        target["IEF"] = -EQUITY_SIZE * equity - CREDIT_SIZE * credit
        target["TLT"] = TERM_SIZE * term
        target["SHY"] = -TERM_SIZE * term
        return target

    def _growth_score(self, prices: pd.DataFrame) -> float | None:
        """Average z-score of the three log ratios over 24 month-ends."""
        scores = []
        for top, bottom in GROWTH_PAIRS:
            ratio = np.log(prices[top] / prices[bottom]).dropna()
            month_end = ratio.groupby(ratio.index.to_period("M")).last()
            if len(month_end) < GROWTH_MONTHS:
                return None
            window = month_end.iloc[-GROWTH_MONTHS:]
            std = float(window.std(ddof=1))
            if not std > 0.0:
                return None
            scores.append((float(window.iloc[-1]) - float(window.mean())) / std)
        return sum(scores) / len(scores)

    def _risk_appetite(self, prices: pd.DataFrame) -> float | None:
        """63-day sum of volatility-scaled risky minus safe returns."""
        closes = prices[RISKY + SAFE].dropna()
        if len(closes) < VOL_DAYS + 1:
            return None
        returns = closes.pct_change().iloc[1:]
        vol = returns.iloc[-VOL_DAYS:].std(ddof=1)
        if not bool((vol > 0.0).all()):
            return None
        scaled = returns.iloc[-MOMENTUM_DAYS:] / vol
        difference = scaled[RISKY].mean(axis=1) - scaled[SAFE].mean(axis=1)
        return float(difference.sum())
