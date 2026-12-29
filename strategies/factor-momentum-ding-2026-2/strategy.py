"""Cross-sectional factor momentum (long-short equity factors).

Paper: Ding, M. (2026), "Factor Momentum Crashes: The Left Tail of Cross-Sectional
Factor Momentum and Its Cost-Adjusted Robustness", Zenodo (preprint).
doi:10.5281/zenodo.24842599

Rules (meta.json "rules"):
1. Use five factor portfolios: market (MKT), size (SMB), value (HML), stock
   momentum (MOM) and short-term reversal (STREV). The paper's sixth factor,
   long-term reversal, is left out because its history cannot be built from the
   available prices.
2. ETF factors (our choice of proxies): MKT is long 100% SPY, and its monthly
   return for ranking is SPY's return minus BIL's return. SMB is long 100% IWM
   and short 100% IWB. HML is long 100% IWD and short 100% IWF. A long-short
   factor's monthly return is the long ETF's return minus the short ETF's return.
3. Stock factors (our choice of construction), using S&P 500 members on the
   decision date, equal-weighted, with the top and bottom 30% by the sorting
   return (number per side = floor of 0.3 times the eligible stocks). For the
   portfolio held in month k, MOM is long the top 30% and short the bottom 30%
   by the return from the end of month k-13 to the end of month k-2. STREV is
   long the bottom 30% and short the top 30% by the return of month k-1. Each
   side sums to 100%.
4. Month-end prices are the adjusted closes on the last session of each month. A
   factor's return for month k is the return over month k of the portfolio formed
   at the end of month k-1. For the stock factors it is the mean month-k return of
   the long stocks minus that of the short stocks.
5. At each month-end, before month t starts, compute for each of the five factors
   the compounded return over months t-12 through t-2 (11 monthly returns). The
   month just ending, t-1, is skipped.
6. Rank the five factors on this signal. Go long the two highest and short the two
   lowest, equal-weighted within each leg; the middle factor is not held (our
   choice, as five factors do not split into halves).
7. Target weights are the mean of the two long factors' instrument weights minus
   the mean of the two short factors' instrument weights, netted instrument by
   instrument, using the MOM and STREV stock baskets formed at this month-end. If
   the sum of absolute weights exceeds 2, scale all weights proportionally down to
   2. Otherwise do not scale.
8. Rebalance at each month-end and hold for the following month. Take no position
   until all five factors have all 11 monthly returns.

Implementation notes
* P(0) is the decision date's close and P(-1), P(-2), ... are the closes on the
  last session of each earlier month. Signal month k (k = -11..-1) runs from
  P(k-1) to P(k). The oldest MOM sort needs P(-24), so 25 month-ends are needed.
* The engine's forced first decision need not be a month-end; its close then
  stands in for P(0).
* Data limit: the index price history allows a lookback of at most 502 sessions,
  and 24 months can be a few sessions longer than that. When the window is full
  but starts just after P(-24), the close on its first row stands in for P(-24).
  This affects only the start of the oldest MOM sorting window (signal month
  k = -11).
* For past factor returns a stock is eligible if it has prices at both ends of the
  sorting window and of the return month. For the current baskets it needs prices
  at both ends of the sorting window and on the decision date.
* The six ETFs are never sorted as stocks. BIL is never traded.
* Ties: stocks are ordered by (sorting return, ticker); factors with equal signals
  rank in the order MKT, SMB, HML, MOM, STREV (earlier ranks higher).
* A scaled portfolio is set a hair (1e-12, relative) under gross 2, so that
  floating-point rounding cannot push it over the engine's limit.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK = 502
N_MONTH_ENDS = 25
SIGNAL_MONTHS = 11
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-12
FACTORS = ["MKT", "SMB", "HML", "MOM", "STREV"]
ETFS = ["SPY", "IWM", "IWB", "IWD", "IWF", "BIL"]


def _sort_baskets(signal: pd.Series) -> tuple[list[str], list[str]]:
    """Tickers in the bottom and top 30% of the non-missing sorting returns."""
    ranked = signal.dropna().sort_index().sort_values(kind="stable")
    n_side = (3 * len(ranked)) // 10
    if n_side == 0:
        return [], []
    return list(ranked.index[:n_side]), list(ranked.index[-n_side:])


def _long_short(longs: list[str], shorts: list[str]) -> dict[str, float]:
    """Equal-weighted basket with each side summing to 100%."""
    legs = {t: 1.0 / len(longs) for t in longs}
    legs.update({t: -1.0 / len(shorts) for t in shorts})
    return legs


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "IWM", "IWB", "IWD", "IWF", "BIL"]
    rebalance = "M"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_month_last = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[is_month_last]
        # A full window just short of P(-24): its first close stands in for it.
        if len(month_end) == N_MONTH_ENDS - 1 and len(prices) >= LOOKBACK:
            month_end = pd.concat([prices.iloc[:1], month_end])
        if len(month_end) < N_MONTH_ENDS:
            return {}
        month_end = month_end.iloc[-N_MONTH_ENDS:]

        stocks = sorted(t for t in prices.columns if t not in ETFS)
        etf_px = month_end[ETFS]
        stock_px = month_end[stocks]
        last = N_MONTH_ENDS - 1  # row of P(0); row of P(k) is last + k

        history = []
        for k in range(-SIGNAL_MONTHS, 0):
            etf_ret = etf_px.iloc[last + k] / etf_px.iloc[last + k - 1] - 1.0
            stock_ret = stock_px.iloc[last + k] / stock_px.iloc[last + k - 1] - 1.0

            mom_sort = stock_px.iloc[last + k - 2] / stock_px.iloc[last + k - 13] - 1.0
            losers, winners = _sort_baskets(mom_sort.where(stock_ret.notna()))
            mom = stock_ret[winners].mean() - stock_ret[losers].mean()

            rev_sort = stock_px.iloc[last + k - 1] / stock_px.iloc[last + k - 2] - 1.0
            low, high = _sort_baskets(rev_sort.where(stock_ret.notna()))
            strev = stock_ret[low].mean() - stock_ret[high].mean()

            history.append({
                "MKT": etf_ret["SPY"] - etf_ret["BIL"],
                "SMB": etf_ret["IWM"] - etf_ret["IWB"],
                "HML": etf_ret["IWD"] - etf_ret["IWF"],
                "MOM": mom,
                "STREV": strev,
            })

        monthly = pd.DataFrame(history, columns=FACTORS)
        if monthly.isna().any().any():
            return {}
        signal = (1.0 + monthly).prod() - 1.0
        ranked = sorted(FACTORS, key=lambda f: -float(signal[f]))

        # Stock baskets formed at this month-end, for the coming month.
        latest = stock_px.iloc[last]
        mom_sort = stock_px.iloc[last - 1] / stock_px.iloc[last - 12] - 1.0
        losers, winners = _sort_baskets(mom_sort.where(latest.notna()))
        rev_sort = latest / stock_px.iloc[last - 1] - 1.0
        low, high = _sort_baskets(rev_sort)

        factor_weights = {
            "MKT": {"SPY": 1.0},
            "SMB": {"IWM": 1.0, "IWB": -1.0},
            "HML": {"IWD": 1.0, "IWF": -1.0},
            "MOM": _long_short(winners, losers),
            "STREV": _long_short(low, high),
        }

        target: dict[str, float] = {}
        for leg, share in ((ranked[:2], 0.5), (ranked[-2:], -0.5)):
            for factor in leg:
                for ticker, weight in factor_weights[factor].items():
                    target[ticker] = target.get(ticker, 0.0) + share * weight

        gross = sum(abs(w) for w in target.values())
        scale = MAX_GROSS * (1.0 - ROUNDING_MARGIN) / gross if gross > MAX_GROSS else 1.0
        return {t: float(w * scale) for t, w in target.items() if w != 0.0}
