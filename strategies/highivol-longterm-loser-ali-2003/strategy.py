"""Long-term losers minus winners among high arbitrage-risk stocks.

Paper: Ali, A., Hwang, L.-S. and Trombley, M. A. (2003), "Arbitrage risk and the
book-to-market anomaly", Journal of Financial Economics 69(2), 355-373.
doi:10.1016/s0304-405x(03)00116-8

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes up to
   and including that date. Let t be the decision date and count lookbacks in
   sessions.
2. The candidates are the S&P 500 members on the decision date. SPY is never a
   candidate and always has weight 0.
3. A stock is eligible only if it has a valid close at t, t-252 and t-500, and
   at least 240 valid daily simple returns among the last 252 sessions.
4. For each eligible stock, run an OLS regression, with an intercept, of its
   daily simple returns on SPY's daily simple returns over the last 252
   sessions, using only the days on which both returns exist.
5. The stock's arbitrage risk is the standard deviation of the residuals.
6. Keep the third of eligible stocks with the highest residual standard
   deviation (eligible count divided by 3, rounded down).
7. For each kept stock, compute the value proxy as close(t-252) / close(t-500) - 1.
8. Rank the kept stocks by this return. Go long the third with the lowest returns
   and short the third with the highest returns (each leg = kept count divided by
   3, rounded down).
9. Weight stocks equally within each leg: longs sum to +0.5 and shorts to -0.5
   of NAV.
10. All other stocks have weight 0. Hold until the next month-end rebalance. If
    fewer than 90 stocks are eligible, hold nothing.

Implementation notes
* lookback = 501 rows, so that both t and t-500 are in the window. With fewer
  rows the strategy holds nothing.
* A valid close is a positive, non-missing price. Missing closes are not
  forward-filled, so a return exists only if both of its closes do.
* The residual standard deviation uses ddof=1 (only the ranking matters).
* Ranking ties are broken by ticker name: names are sorted alphabetically and
  then ranked with a stable sort.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
REG_WINDOW = 252
VALUE_START = 500
MIN_RETURNS = 240
MIN_ELIGIBLE = 90
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = VALUE_START + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < VALUE_START + 1:
            return {}

        tickers = sorted(c for c in prices.columns if c != MARKET)
        closes = prices[tickers].where(prices[tickers] > 0)
        window = closes.iloc[-(REG_WINDOW + 1):]
        returns = (window / window.shift(1) - 1.0).iloc[1:]

        has_closes = (
            closes.iloc[-1].notna()
            & closes.iloc[-(REG_WINDOW + 1)].notna()
            & closes.iloc[-(VALUE_START + 1)].notna()
        )
        eligible = has_closes & (returns.notna().sum() >= MIN_RETURNS)
        names = [t for t in tickers if eligible[t]]
        if len(names) < MIN_ELIGIBLE:
            return {}

        risk = self._residual_std(returns[names], prices[MARKET])
        kept = risk.sort_values(ascending=False, kind="mergesort").iloc[: len(names) // 3]

        kept_names = sorted(kept.index)
        value = (
            closes[kept_names].iloc[-(REG_WINDOW + 1)]
            / closes[kept_names].iloc[-(VALUE_START + 1)]
            - 1.0
        )
        ranked = value.sort_values(kind="mergesort")
        leg = len(ranked) // 3
        if leg == 0:
            return {}

        target = {t: LEG_GROSS / leg for t in ranked.index[:leg]}
        target.update({t: -LEG_GROSS / leg for t in ranked.index[-leg:]})
        return target

    @staticmethod
    def _residual_std(returns: pd.DataFrame, market: pd.Series) -> pd.Series:
        """Std of market-model residuals, each stock on its own valid days."""
        window = market.where(market > 0).iloc[-(REG_WINDOW + 1):]
        x = (window / window.shift(1) - 1.0).iloc[1:].to_numpy(dtype=float)[:, None]
        y = returns.to_numpy(dtype=float)

        both = np.isfinite(y) & np.isfinite(x)
        count = both.sum(axis=0)
        x_used = np.where(both, x, 0.0)
        y_used = np.where(both, y, 0.0)
        dx = np.where(both, x_used - x_used.sum(axis=0) / np.maximum(count, 1), 0.0)
        dy = np.where(both, y_used - y_used.sum(axis=0) / np.maximum(count, 1), 0.0)

        sxx = (dx ** 2).sum(axis=0)
        beta = (dx * dy).sum(axis=0) / np.where(sxx > 0.0, sxx, 1.0)
        resid = dy - beta * dx
        std = np.sqrt((resid ** 2).sum(axis=0) / np.maximum(count - 1, 1))
        std = np.where((count > 2) & (sxx > 0.0), std, np.nan)
        return pd.Series(std, index=returns.columns).dropna()
