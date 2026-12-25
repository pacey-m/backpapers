"""Pension policy mix with tolerance-band rebalancing.

Paper: Louton, D. A., McCarthy, J., Rush, S., Saraoğlu, H. and Sosa, O. (2015),
"Tactical asset allocation for US pension investors: How tactical should the
plan be?", Journal of Asset Management. doi:10.1057/jam.2015.26

Rules (meta.json "rules"):
1. Policy weights: SPY 30%, IWM 5%, EFA 20%, EEM 5%, AGG 30%, VNQ 5%, DBC 5%
   (total 100%, long only, no leverage).
2. Tolerance bands, in absolute percentage points around the policy weight:
   plus or minus 5 points for SPY, EFA and AGG; plus or minus 2 points for IWM,
   EEM, VNQ and DBC.
3. Decisions are made at each month-end close.
4. At each decision, take as anchor the last December month-end strictly before
   the decision date. At the anchor the portfolio is set to the policy weights.
5. Simulate the portfolio month-end by month-end from the anchor up to the
   decision date. At each step, multiply each weight by the ETF's gross return
   (adjusted close at this month-end divided by adjusted close at the previous
   month-end), then divide by the sum so the weights total 100%.
6. In the simulation, if at a month-end any ETF's drifted weight differs from its
   policy weight by more than its band, all seven weights are reset to the policy
   weights at that month-end.
7. If the decision date is a December month-end, or the simulation resets the
   weights on the decision date itself, trade to the policy weights.
8. Otherwise make no trade and let the holdings drift. On the very first decision
   of the backtest, with no holdings yet, buy the simulated drifted weights for
   that date.

Implementation notes
* A month-end is the last session of each calendar month in the price window.
* The anchor is the last month-end of a December in an earlier calendar year than
  the decision date.
* A breach is strictly greater than the band, with a tolerance of 1e-9 for
  floating-point error.
* The engine's forced first decision (two sessions before 2018) is not a
  month-end. There the latest close stands in for the current month-end in the
  simulation, and it does not count as a December month-end.
* "No holdings yet" is read from ctx.holdings.
* lookback = 300 sessions always reaches back to the previous December month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "IWM", "EFA", "EEM", "AGG", "VNQ", "DBC"]
POLICY = {"SPY": 0.30, "IWM": 0.05, "EFA": 0.20, "EEM": 0.05, "AGG": 0.30, "VNQ": 0.05, "DBC": 0.05}
BANDS = {"SPY": 0.05, "IWM": 0.02, "EFA": 0.05, "EEM": 0.02, "AGG": 0.05, "VNQ": 0.02, "DBC": 0.02}
TOLERANCE = 1e-9


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "EFA", "EEM", "AGG", "VNQ", "DBC"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.date.month == 12 and ctx.is_month_end:
            return dict(POLICY)

        month_end = prices[TICKERS].groupby(prices.index.to_period("M")).last()
        is_anchor = (month_end.index.month == 12) & (month_end.index.year < ctx.date.year)
        anchors = month_end.index[is_anchor]
        if len(anchors) == 0:
            return None

        path = month_end.loc[anchors[-1]:]
        gross_returns = (path / path.shift(1)).iloc[1:]

        policy = pd.Series(POLICY)[TICKERS]
        bands = pd.Series(BANDS)[TICKERS]
        simulated = policy
        reset = False  # after the loop: whether the decision date itself reset
        for _, gross in gross_returns.iterrows():
            drifted = simulated * gross
            drifted = drifted / drifted.sum()
            reset = bool(((drifted - policy).abs() > bands + TOLERANCE).any())
            simulated = policy if reset else drifted

        if reset:
            return dict(POLICY)
        if ctx.holdings:
            return None
        return {t: float(simulated[t]) for t in TICKERS}
