"""Low-beta minus high-beta S&P 500 stocks.

Paper: Oyedeko, Y. O., Kolawole, O. S., Samson, R. and Voloshyna, O. (2023),
"Moderating Effect of Tactical Asset Allocation on the Risk-Return Relationship
in the Nigerian Stock Market", Oblik i finansi 2(100), 83-91.
doi:10.33146/2307-9878-2023-2(100)-83-91

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. The candidates are the S&P 500
   members on that date. SPY is never traded and is not ranked.
2. For each member, take the last 253 adjusted daily closes up to and including
   the decision date and compute 252 simple daily returns. Compute SPY's returns
   over the same dates.
3. A member is eligible only if all 253 of its closes are present.
4. Beta is the sample covariance of the stock's returns with SPY's returns
   divided by the sample variance of SPY's returns, over those 252 days.
5. Sort eligible stocks by beta. Let N be the number of eligible stocks divided
   by 5, rounded down.
6. Go long the N lowest-beta stocks with a weight of +1/N each (+100% of NAV in
   total).
7. Short the N highest-beta stocks with a weight of -1/N each (-100% of NAV in
   total).
8. All other instruments, including SPY, have zero weight. Gross exposure is 200%
   and net dollar exposure is zero. No beta neutralisation or volatility scaling
   is applied.
9. If fewer than 100 stocks are eligible, hold no positions.

Implementation notes
* Missing prices are not forward-filled. Members with any NaN in the 253-row
  window are dropped before returns are computed.
* Covariance and variance both use ddof=1.
* Beta ties are broken by ticker: sort by ticker, then stable sort on beta.
* If SPY lacks 253 closes or its returns have no variance, hold no positions.
* An empty dict sets every weight to zero, including former members.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied on that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
CLOSES = 253
QUANTILES = 5
MIN_ELIGIBLE = 100


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-CLOSES:]
        if len(window) < CLOSES or MARKET not in window.columns:
            return {}
        if window[MARKET].isna().any():
            return {}

        members = window.drop(columns=MARKET)
        members = members.loc[:, members.notna().all()]
        if members.shape[1] < MIN_ELIGIBLE:
            return {}

        market = window[MARKET].pct_change().iloc[1:]
        market_var = float(market.var(ddof=1))
        if not market_var > 0.0:
            return {}

        returns = members.pct_change().iloc[1:]
        demeaned = returns - returns.mean()
        covariance = demeaned.mul(market - market.mean(), axis=0).sum() / (len(market) - 1)
        beta = (covariance / market_var).sort_index().sort_values(kind="stable")

        count = len(beta) // QUANTILES
        weight = 1.0 / count
        target = {ticker: weight for ticker in beta.index[:count]}
        target.update({ticker: -weight for ticker in beta.index[-count:]})
        return target
