"""Change in idiosyncratic volatility long-short (S&P 500).

Paper: Pettersson, J. (2015), "Essays on Momentum and Risk", Publications of the
Hanken School of Economics No. 289 (doctoral thesis, Essay 3).
http://hdl.handle.net/10138/155628

Rules (meta.json "rules"):
1. Universe: on the last session of each month, consider the stocks that are
   S&P 500 members on that date. Rank and trade only these. The ETFs always have
   zero weight.
2. Windows: let E0 be the decision date and Ek the last session of the month k
   months earlier. The recent window is the 11 months of daily returns after E12
   up to and including E1, so the latest month is skipped. The past window is
   the 36 months of daily returns after E48 up to and including E12.
3. Factor proxies from daily simple returns: market = VTI. Size = IWM minus IWB
   (our choice). Value = the average of IWD and IWN minus the average of IWF and
   IWO (our choice).
4. Separately for each stock and each window, run an OLS regression of the
   stock's daily return on a constant, the same-day market return, the previous
   session's market return, the size factor and the value factor. Idiosyncratic
   volatility is the standard deviation of that window's residuals.
5. Eligibility (our choice): a stock needs a close at E48 and at least 90% of
   the daily returns in each of the two windows. Without 48 months of price
   history, or with fewer than 50 eligible stocks, hold nothing.
6. Signal: volatility ratio = idiosyncratic volatility in the recent window
   divided by idiosyncratic volatility in the past window.
7. Sort the eligible stocks by the ratio into five groups of equal size. Buy the
   group with the lowest ratios and sell short the group with the highest ratios.
8. Weights: equal within each group. The long leg totals +100% of NAV and the
   short leg -100% of NAV (leg size is our choice). All other stocks have zero
   weight.
9. Hold for one month, then form both legs again at the next month-end.

Implementation notes
* Ek is the last session of each calendar month in the price window. E0 is the
  decision date itself, also on the engine's forced first decision, which is not
  a month-end.
* Daily returns are not forward-filled: a day with a missing close on either
  side is dropped from that stock's regression. The 90% test counts the returns
  present against all sessions in the window.
* The T-bill rate is not subtracted before the regressions. The residual
  standard deviation uses ddof=1.
* A stock also needs a close on the decision date and a positive past-window
  volatility.
* Each extreme group holds n // 5 stocks; ties in the ratio are broken by ticker.
* lookback = 1060 sessions covers E48, the session before it (for the lagged
  market return) and a partial current month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["VTI", "IWB", "IWM", "IWD", "IWF", "IWN", "IWO"]
SKIP_MONTHS = 1       # the recent window ends at E1
RECENT_MONTHS = 12    # the recent window starts after E12, where the past window ends
HISTORY_MONTHS = 48   # the past window starts after E48
MIN_COVERAGE = 0.9
MIN_ELIGIBLE = 50
N_GROUPS = 5
LEG = 1.0


def _residual_vol(returns: np.ndarray, design: np.ndarray) -> float:
    """Standard deviation of the OLS residuals, using the days with complete data."""
    valid = np.isfinite(returns) & np.isfinite(design).all(axis=1)
    x = design[valid]
    y = returns[valid]
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    return float(np.std(y - x @ coef, ddof=1))


class Strategy(BaseStrategy):
    universe = ["SP500", "VTI", "IWB", "IWM", "IWD", "IWF", "IWN", "IWO"]
    rebalance = "M"
    lookback = 1060

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = np.asarray(prices.index.year * 12 + prices.index.month)
        # Row numbers of the month-ends; the last row (the decision date) is E0.
        ends = np.append(np.flatnonzero(month[1:] != month[:-1]), len(month) - 1)
        if len(ends) <= HISTORY_MONTHS:
            return {}
        e1 = int(ends[-1 - SKIP_MONTHS])
        e12 = int(ends[-1 - RECENT_MONTHS])
        e48 = int(ends[-1 - HISTORY_MONTHS])

        closes = prices.to_numpy(dtype=float)
        returns = np.full(closes.shape, np.nan)
        returns[1:] = closes[1:] / closes[:-1] - 1.0

        column = {ticker: i for i, ticker in enumerate(prices.columns)}
        etf = {ticker: returns[:, column[ticker]] for ticker in ETFS}
        market = etf["VTI"]
        lagged_market = np.full(len(market), np.nan)
        lagged_market[1:] = market[:-1]
        size = etf["IWM"] - etf["IWB"]
        value = (etf["IWD"] + etf["IWN"]) / 2.0 - (etf["IWF"] + etf["IWO"]) / 2.0
        design = np.column_stack([np.ones(len(market)), market, lagged_market, size, value])

        recent = slice(e12 + 1, e1 + 1)
        past = slice(e48 + 1, e12 + 1)

        ranked: list[tuple[float, str]] = []
        for ticker, i in column.items():
            if ticker in ETFS:
                continue
            if not (np.isfinite(closes[e48, i]) and np.isfinite(closes[-1, i])):
                continue
            stock = returns[:, i]
            if (np.isfinite(stock[recent]).mean() < MIN_COVERAGE
                    or np.isfinite(stock[past]).mean() < MIN_COVERAGE):
                continue
            past_vol = _residual_vol(stock[past], design[past])
            if not past_vol > 0.0:
                continue
            ratio = _residual_vol(stock[recent], design[recent]) / past_vol
            if np.isfinite(ratio):
                ranked.append((float(ratio), ticker))

        if len(ranked) < MIN_ELIGIBLE:
            return {}
        ranked.sort()
        group = len(ranked) // N_GROUPS
        target = {ticker: LEG / group for _, ticker in ranked[:group]}
        target.update({ticker: -LEG / group for _, ticker in ranked[-group:]})
        return target
