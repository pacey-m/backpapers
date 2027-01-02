"""Six-month momentum deciles with six-month overlapping holding.

Paper: Hou, K., Xue, C. and Zhang, L. (2015), "Digesting Anomalies: An
Investment Approach", Review of Financial Studies. doi:10.1093/rfs/hhu068

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, take the S&P 500 members on that
   date. Exclude financial firms (SIC code 6000-6999, our choice of code range)
   and firms with negative book equity. Book equity is shareholders' equity
   (equity, or assets minus liabilities if equity is missing) plus deferred_tax
   (0 if missing) minus preferred (0 if missing), from the latest filed fiscal
   quarter, or the latest fiscal year if no quarter is available. A stock whose
   book equity cannot be computed stays in (our choice).
2. Signal: let P(j) be the adjusted close on the last session of the month j
   months before the decision month (P(0) is the decision date). The signal of
   the newest selection is P(1)/P(7) - 1, the return over six months that skips
   the most recent month. A stock needs both prices to be ranked.
3. Deciles: rank the eligible stocks on the signal and cut them into ten groups
   at the decile breakpoints of the eligible stocks. Winners are the top decile
   and losers are the bottom decile.
4. Value weighting: within the winner decile and within the loser decile, weight
   each stock in proportion to its market value (shares outstanding times price)
   on the decision date. A stock with no market value is left out (our choice).
   Each decile's weights sum to 1.
5. Overlapping holding: six sub-portfolios are held, formed at the current
   month-end and the five before it. The one formed k months ago (k = 0 to 5)
   ranks on P(k+1)/P(k+7) - 1, applied to the members and eligibility known on
   the current decision date (our choice), and is value-weighted with current
   market values.
6. Portfolio: long the winners and short the losers, winner minus loser. A
   stock's target weight is the simple average over the six sub-portfolios of
   its winner weight minus its loser weight, giving at most 100% of NAV long and
   100% short. Rebalance monthly; trades execute at the next session's close.

Implementation notes
* A month-end close is the price on the last session of each calendar month in
  the window. A price missing on that session is not filled from earlier days.
  On the engine's forced initial decision (not a month-end) the latest close
  stands in for P(0).
* Book equity comes from the latest reported quarter; where it cannot be computed
  from that quarter, the latest reported fiscal year is used.
* A stock with a missing SIC code is not treated as financial.
* Ties in the signal are broken by ticker. A stock with no market value still
  counts toward the decile breakpoints but gets no weight.
* Market value is ctx.accounts.market_cap (the whole company for each of its
  share classes).
* A sub-portfolio that cannot be formed (not enough price history, fewer than 10
  ranked stocks, or an empty decile) is left out, and the average is taken over
  the ones that can be formed.
* lookback = 300 sessions covers the 13 month-ends needed (P(0) to P(12)).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

SUB_PORTFOLIOS = 6
SKIP_MONTHS = 1
FORMATION_MONTHS = 6
DECILE = 0.10
MIN_RANKED = 10
SIC_FINANCIAL = (6000, 6999)


def _book_equity(table) -> pd.Series:
    """Book equity from the latest period of ``accounts.quarterly`` or ``accounts.annual``."""
    equity = table("equity").iloc[0]
    equity = equity.fillna(table("assets").iloc[0] - table("liabilities").iloc[0])
    deferred_tax = table("deferred_tax").iloc[0].fillna(0.0)
    preferred = table("preferred").iloc[0].fillna(0.0)
    return equity + deferred_tax - preferred


def _eligible(accounts: Accounts, tickers: pd.Index) -> pd.Index:
    """Members that are neither financial firms nor have negative book equity."""
    book = _book_equity(accounts.quarterly).fillna(_book_equity(accounts.annual)).reindex(tickers)
    industry = accounts.industry.reindex(tickers)
    financial = industry.between(SIC_FINANCIAL[0], SIC_FINANCIAL[1])
    negative = book < 0.0
    return tickers[~(financial | negative).to_numpy(dtype=bool)]


def _value_weights(stocks: pd.Index, market_cap: pd.Series) -> pd.Series:
    """Weights proportional to market value, summing to 1 (empty if none has a value)."""
    cap = market_cap.reindex(stocks)
    cap = cap[np.isfinite(cap) & (cap > 0.0)]
    return cap / cap.sum()


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.accounts is None:
            return {}
        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[last_of_month]
        eligible = _eligible(ctx.accounts, prices.columns)
        market_cap = ctx.accounts.market_cap

        total = pd.Series(0.0, index=prices.columns)
        formed = 0
        for k in range(SUB_PORTFOLIOS):
            recent = k + SKIP_MONTHS
            start = recent + FORMATION_MONTHS
            if len(month_end) <= start:
                break
            signal = month_end.iloc[-1 - recent] / month_end.iloc[-1 - start] - 1.0
            signal = signal.reindex(eligible).replace([np.inf, -np.inf], np.nan).dropna()
            if len(signal) < MIN_RANKED:
                continue
            ranks = signal.sort_index().rank(method="first")
            winners = ranks.index[ranks > ranks.quantile(1.0 - DECILE)]
            losers = ranks.index[ranks <= ranks.quantile(DECILE)]
            long_side = _value_weights(winners, market_cap)
            short_side = _value_weights(losers, market_cap)
            if long_side.empty or short_side.empty:
                continue
            total = total.add(long_side.reindex(total.index, fill_value=0.0))
            total = total.sub(short_side.reindex(total.index, fill_value=0.0))
            formed += 1

        if formed == 0:
            return {}
        target = total / formed
        return {t: float(w) for t, w in target.items() if w != 0.0}
